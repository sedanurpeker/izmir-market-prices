"""Read the three file formats of the market and make one clean price table."""

import csv
import io
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .products import PRODUCTS

LETTERS = str.maketrans("ÇĞİÖŞÜI", "CGIOSUI")
COLUMNS = ["day", "name", "unit", "low", "high"]
# A price this many times over or under the days around it is a mistake in the bulletin.
JUMP = 1.8


def plain_name(name: str) -> str:
    """The files write the same product as "BİBER  SİVRİ" and "BIBER SIVRI"."""
    return re.sub(r"\s+", " ", name.upper().translate(LETTERS)).strip()


def turkish_number(text: str) -> float:
    return float(text.replace(".", "").replace(",", "."))


def read_year(path: Path) -> pd.DataFrame:
    """A normal table with one row for each product and day."""
    table = pd.read_csv(path, sep=";", encoding="utf-8-sig")
    return table[["TARIH", "MAL_ADI", "BIRIM", "ASGARI_UCRET", "AZAMI_UCRET"]].set_axis(COLUMNS, axis=1)


def read_report(path: Path) -> pd.DataFrame:
    """The 2025 file is a printed report: a title line for each day and two products side by side."""
    rows, day = [], None
    for cells in csv.reader(io.StringIO(path.read_bytes().decode("cp1254")), delimiter=";"):
        first = cells[0].strip()
        if first == "Bülten Tarihi":
            day = pd.to_datetime(cells[4], format="%d.%m.%Y").strftime("%Y-%m-%d")
        elif first.isdigit():
            rows.append((day, cells[1], cells[5], turkish_number(cells[6]), turkish_number(cells[8])))
            if cells[12].strip():
                rows.append((day, cells[12], cells[14], turkish_number(cells[15]), turkish_number(cells[16])))
    return pd.DataFrame(rows, columns=COLUMNS)


def read_day(path: Path) -> pd.DataFrame:
    """The answer of the daily web service. It is empty on days without a market."""
    answer = json.loads(path.read_text(encoding="utf-8"))
    rows = [
        (answer["BultenTarihi"][:10], item["MalAdi"], item["Birim"], item["AsgariUcret"], item["AzamiUcret"])
        for item in answer.get("HalFiyatListesi") or []
    ]
    return pd.DataFrame(rows, columns=COLUMNS)


def read_all(folder: Path) -> pd.DataFrame:
    parts = []
    for path in sorted(folder.glob("*.csv")):
        is_table = b"TARIH" in path.read_bytes()[:20]
        parts.append(read_year(path) if is_table else read_report(path))
    parts += [read_day(path) for path in sorted((folder / "days").glob("*.json"))]
    table = pd.concat([part for part in parts if len(part)], ignore_index=True)
    return table.assign(name=table["name"].map(plain_name), day=pd.to_datetime(table["day"]))


def is_mistake(price: pd.Series) -> pd.Series:
    """Find short jumps: the price is far from the days before and after, and these days agree with each other."""
    before, after = price.shift(1).rolling(3, min_periods=2).median(), price[::-1].shift(1).rolling(3, min_periods=2).median()[::-1]
    far = (np.maximum(price / before, before / price) > JUMP) & (np.maximum(price / after, after / price) > JUMP)
    same_side = (price > before) == (price > after)
    agree = np.maximum(before / after, after / before) < 1.3
    return far & same_side & agree


def clean(raw: pd.DataFrame, report=lambda text: None) -> pd.DataFrame:
    """One price for each product and day, with the old and new names of a product joined."""
    tables = []
    for product in PRODUCTS:
        names = {name: order for order, name in enumerate(product.names)}
        table = raw[raw["name"].isin(names)]
        table = table.assign(order=table["name"].map(names)).sort_values(["day", "order"]).drop_duplicates("day", keep="last")
        tables.append(table.assign(product=product.id))
    table = pd.concat(tables, ignore_index=True)
    report(f"{len(raw):,} rows of {raw['name'].nunique()} names, {len(table):,} rows of {len(PRODUCTS)} products")

    # The lowest and highest price are in the wrong order in a few rows.
    wrong = table["low"] > table["high"]
    table.loc[wrong, ["low", "high"]] = table.loc[wrong, ["high", "low"]].to_numpy()
    report(f"{wrong.sum()} rows with the lowest and highest price in the wrong order")
    table["price"] = ((table["low"] + table["high"]) / 2).round(2)
    mistake = table.groupby("product", group_keys=False)["price"].apply(is_mistake).astype(bool)
    report(f"{mistake.sum()} short jumps removed")
    return table.loc[~mistake, ["product", "day", "low", "high", "price"]].reset_index(drop=True)
