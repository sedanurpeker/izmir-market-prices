import json
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.linear_model import Ridge

import collect
from app import app
from market.clean import clean, is_mistake, plain_name, read_all, turkish_number
from market.database import build, query
from market.forecast import Outlook, features, training_table
from market.products import PRODUCTS
from market.seasons import month_indexes
from train import errors

client = TestClient(app)


def series(values, product="domates", start="2015-01-05"):
    days = pd.date_range(start, periods=len(values), freq="W-MON")
    values = np.asarray(values, dtype=float)
    return pd.DataFrame({"product": product, "day": days, "low": values * 0.8, "high": values * 1.2, "price": values})


def test_names_and_numbers():
    assert plain_name("BİBER   SİVRİ ") == plain_name("BIBER SIVRI") == "BIBER SIVRI"
    assert turkish_number("1.250,5") == 1250.5


def test_all_three_file_formats_are_read(tmp_path):
    (tmp_path / "2024.csv").write_text(
        "TARIH;MAL_TURU;MAL_ADI;BIRIM;ASGARI_UCRET;AZAMI_UCRET;ORTALAMA_UCRET\n2024-12-31;SEBZE;HAVUÇ;kg;8;12;10\n", encoding="utf-8-sig")
    report = [[""] * 18 for _ in range(4)]
    report[0][3] = "T.C.\r\nİZMİR"
    report[1][0], report[1][4] = "Bülten Tarihi ", "2.01.2025"
    report[2][:10] = ["1", "HAVUÇ", "", "", "", "KG", "9", "", "13,5", "11,25"]
    report[2][11:] = ["2", "MARUL", "", "ADET", "20", "30", "25"]
    report[3][:10] = ["3", "ISPANAK", "", "", "", "KG", "10", "", "20", "15"]
    (tmp_path / "2025.csv").write_bytes("\n".join(";".join(f'"{cell}"' for cell in row) for row in report).encode("cp1254"))
    (tmp_path / "days").mkdir()
    (tmp_path / "days" / "2026-01-01.json").write_text("{}", encoding="utf-8")
    item = {"MalAdi": "HAVUÇ", "Birim": "KG", "AsgariUcret": 10, "AzamiUcret": 20, "OrtalamaUcret": 15}
    (tmp_path / "days" / "2026-01-02.json").write_text(json.dumps({"BultenTarihi": "2026-01-02T00:00:00", "HalFiyatListesi": [item]}), encoding="utf-8")
    table = clean(read_all(tmp_path))
    carrots = table[table["product"] == "havuc"]
    assert carrots["price"].tolist() == [10, 11.25, 15]
    assert set(table["product"]) == {"havuc", "marul", "ispanak"}


def test_old_and_new_names_are_joined():
    raw = pd.DataFrame({
        "name": ["SALATALIK KASA", "SALATALIK", "PATATES TAZE", "PATATES DIGER"], "unit": "KG",
        "day": pd.to_datetime(["2023-12-30", "2024-01-02", "2024-08-23", "2024-08-23"]), "low": [20, 20, 9, 30], "high": [23, 23, 15, 20],
    })
    table = clean(raw)
    assert table[table["product"] == "salatalik"]["price"].tolist() == [21.5, 21.5]
    potato = table[table["product"] == "patates"]
    assert potato[["low", "high"]].to_numpy().tolist() == [[20, 30]]  # the newest name, in the right order


def test_only_short_jumps_are_mistakes():
    assert is_mistake(pd.Series([3.5, 3.5, 3.5, 1.1, 3.5, 3.6, 3.6])).tolist() == [False] * 3 + [True] + [False] * 3
    assert not is_mistake(pd.Series([10.0, 10, 10, 20, 20, 20, 20])).any()  # a real rise stays


def test_cheap_months_are_found_with_inflation():
    weeks = np.arange(52 * 12)
    season = 1 + 0.4 * np.cos(2 * np.pi * (weeks % 52) / 52)  # expensive in January, cheap in July
    months = month_indexes(series(10 * 1.01**weeks * season)).loc["domates"]
    assert months.idxmin() in (6, 7)
    assert months.idxmax() in (12, 1)


def test_future_prices_do_not_change_the_features():
    values = 10 + np.sin(np.arange(700) / 8) + np.random.default_rng(1).normal(0, 0.2, 700)
    full, short = features(series(values)), features(series(values[:600]))
    for name in full:
        assert full[name].iloc[:600].to_numpy() == pytest.approx(short[name].to_numpy(), nan_ok=True), name


def test_saved_outlook_equals_scikit_learn(tmp_path):
    table = training_table(series(10 + np.sin(np.arange(400) / 8)))
    columns = [name for name in table if name not in ("week", "product", "change")]
    center, scale = table[columns].mean(), table[columns].std().replace(0, 1)
    ridge = Ridge(10).fit((table[columns] - center) / scale, table["change"])
    Outlook(columns, center, scale, ridge.coef_, ridge.intercept_, (-0.1, 0.2)).save(tmp_path / "outlook.json")
    saved = Outlook.load(tmp_path / "outlook.json")
    assert saved.predict(table) == pytest.approx(ridge.predict((table[columns] - center) / scale))


def test_errors():
    result = errors(np.log([1.1, 0.9, 1.0]), np.log([1.1, 1.1, 1.0]))
    assert result["direction"] == 50
    assert result["mape"] == pytest.approx(100 * (1.1 / 0.9 - 1) / 3)


def test_database_refuses_wrong_prices(tmp_path):
    build(tmp_path / "test.db")
    assert query("SELECT COUNT(*) AS n FROM products", path=tmp_path / "test.db") == [{"n": len(PRODUCTS)}]
    with closing(sqlite3.connect(tmp_path / "test.db")) as connection, pytest.raises(sqlite3.IntegrityError):
        connection.execute("INSERT INTO prices VALUES ('domates', '2030-01-01', 5, 4, 4.5)")


def test_products():
    answer = client.get("/api/products").json()
    assert len(answer["products"]) == len(PRODUCTS)
    by_id = {product["id"]: product for product in answer["products"]}
    watermelon = by_id["karpuz"]["months"]
    assert min(value for value in watermelon if value) == min(watermelon[6:9])  # cheapest in summer
    assert by_id["kiraz"]["months"][0] is None  # no cherries in January
    for product in answer["products"]:
        assert product["low"] <= product["price"] <= product["high"]
        if product["outlook"]:
            assert product["on_sale"]
            assert product["outlook"]["low"] < product["outlook"]["expected"] < product["outlook"]["high"]


def test_history():
    answer = client.get("/api/products/domates/history").json()
    weeks = [week["week"] for week in answer["weeks"]]
    assert weeks == sorted(set(weeks))
    assert answer["years"][0]["year"] == "2006" and answer["years"][0]["change_percent"] is None
    assert client.get("/api/products/araba/history").status_code == 404


def test_collector_continues_where_it_stopped(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(collect, "RAW", tmp_path)
    monkeypatch.setattr(collect, "get", lambda url: asked.append(url[-10:]) or b'{"a": 1}')
    collect.download_days(collect.FIRST_DAILY)
    collect.download_days(collect.FIRST_DAILY + collect.timedelta(days=1))
    assert asked == ["2026-01-01", "2026-01-02"]
