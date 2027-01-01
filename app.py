"""Web app. Start it with: python -m uvicorn app:app"""

from functools import cache
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from market.database import PRICES_FILE, build, is_old, query
from market.forecast import Outlook
from market.seasons import month_indexes

app = FastAPI(title="Izmir Market Prices")
if is_old():
    build()


@cache
def calculated() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Month indexes and the four-week outlook. They change only with new data, so they are calculated once."""
    prices = pd.read_csv(PRICES_FILE, parse_dates=["day"])
    return month_indexes(prices), Outlook.load().latest(prices)


@app.get("/api/products")
def products() -> dict:
    """Newest price, cheap months and outlook of every product. This is the data of the calendar."""
    months, outlook = calculated()
    rows = query("SELECT * FROM latest_prices ORDER BY name")
    last_day = max(row["day"] for row in rows)
    for row in rows:
        row["months"] = [None if pd.isna(value) else round(value, 2) for value in months.loc[row["id"]]]
        # Products without a price in the last two weeks are out of season.
        row["on_sale"] = (pd.Timestamp(last_day) - pd.Timestamp(row["day"])).days <= 14
        row["outlook"] = None
        if row["on_sale"] and row["id"] in outlook.index:
            row["outlook"] = {name: round(float(value), 3 if name == "change" else 1) for name, value in outlook.loc[row["id"]].items()}
    return {"day": last_day, "products": rows}


@app.get("/api/products/{product_id}/history")
def history(product_id: str) -> dict:
    """Average price of each week and each year."""
    weeks = query(
        """
        SELECT MIN(day) AS week, ROUND(AVG(price), 2) AS price, MIN(low) AS low, MAX(high) AS high
        FROM prices WHERE product_id = ?
        GROUP BY CAST((JULIANDAY(day) - JULIANDAY('2006-01-02')) / 7 AS INTEGER)
        ORDER BY week
        """, (product_id,))
    if not weeks:
        raise HTTPException(404, "Ürün bulunamadı.")
    years = query(
        """
        SELECT year, price, ROUND(100.0 * (price / LAG(price) OVER (ORDER BY year) - 1), 1) AS change_percent
        FROM (SELECT SUBSTR(day, 1, 4) AS year, ROUND(AVG(price), 2) AS price FROM prices WHERE product_id = ? GROUP BY 1)
        ORDER BY year
        """, (product_id,))
    return {"weeks": weeks, "years": years}


# The web page. This line must stay last, because it answers every other address.
app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent / "web", html=True))
