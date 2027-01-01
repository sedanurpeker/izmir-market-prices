"""SQLite database of the app. It is made from data/prices.csv.gz when the app starts for the first time."""

import csv
import gzip
import sqlite3
from contextlib import closing
from pathlib import Path

from .products import PRODUCTS

DATA = Path(__file__).resolve().parents[1] / "data"
PRICES_FILE = DATA / "prices.csv.gz"
DATABASE = DATA / "market.db"
SCHEMA = Path(__file__).with_name("schema.sql")


def build(path: Path = DATABASE, prices_file: Path = PRICES_FILE) -> None:
    temporary = path.with_suffix(".new")
    temporary.unlink(missing_ok=True)
    with closing(sqlite3.connect(temporary)) as connection, gzip.open(prices_file, "rt", encoding="utf-8", newline="") as file:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        with connection:
            connection.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", [(p.id, p.name, p.group, p.unit) for p in PRODUCTS])
            rows = csv.DictReader(file)
            connection.executemany("INSERT INTO prices VALUES (:product, :day, :low, :high, :price)", rows)
    temporary.replace(path)


def is_old(path: Path = DATABASE, prices_file: Path = PRICES_FILE) -> bool:
    return not path.exists() or path.stat().st_mtime < prices_file.stat().st_mtime


def query(sql: str, parameters: tuple = (), path: Path = DATABASE) -> list[dict]:
    with closing(sqlite3.connect(path)) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(sql, parameters)]
