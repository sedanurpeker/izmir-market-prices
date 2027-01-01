"""Price outlook for four weeks. A linear model on weekly prices, saved as a small JSON file."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .seasons import weekly

MODEL_FILE = Path(__file__).resolve().parents[1] / "models" / "outlook.json"
WEEKS = 4


def season_change(logs: pd.DataFrame, weeks: int) -> pd.DataFrame:
    """Average change after the same week of the last ten years. Only past years are used."""
    change = logs.shift(-weeks) - logs
    past = [change.shift(52 * year + near) for year in range(1, 11) for near in (-1, 0, 1)]
    count = sum(table.notna().astype(int) for table in past)
    total = sum(table.fillna(0) for table in past)
    return (total / count.where(count >= 6)).fillna(0)


def features(prices: pd.DataFrame, weeks: int = WEEKS) -> dict[str, pd.DataFrame]:
    """Everything is known at the end of the week of the forecast."""
    logs = np.log(weekly(prices))
    spread = np.log(prices["high"] / prices["low"].clip(lower=0.01))
    tables = {f"change_{n}": logs - logs.shift(n) for n in (1, 2, 4, 8, 13)}
    tables["above_year"] = logs - logs.rolling(52, min_periods=26).mean()
    tables["above_month"] = logs - logs.rolling(4, min_periods=2).mean()
    tables["spread"] = weekly(prices.assign(price=spread))
    tables["season"] = season_change(logs, weeks)
    # The change of the whole market in the same week.
    market = tables["change_4"].mean(axis=1)
    tables["market"] = pd.DataFrame({name: market for name in logs})
    return tables


def training_table(prices: pd.DataFrame, weeks: int = WEEKS) -> pd.DataFrame:
    """One row for each product and week, with the change that really followed."""
    logs = np.log(weekly(prices))
    tables = features(prices, weeks)
    table = pd.concat({name: values.stack() for name, values in tables.items()}, axis=1)
    table["change"] = (logs.shift(-weeks) - logs).stack()
    table = table.dropna(subset=["change", "change_4"]).fillna(0)
    return table.rename_axis(["week", "product"]).reset_index()


class Outlook:
    def __init__(self, columns, center, scale, weights, intercept, limits):
        self.columns, self.intercept = list(columns), float(intercept)
        self.center, self.scale, self.weights = (np.asarray(values, dtype=float) for values in (center, scale, weights))
        self.limits = [float(value) for value in limits]

    def predict(self, table: pd.DataFrame) -> np.ndarray:
        """Expected change of the logarithm of the price."""
        return ((table[self.columns].to_numpy() - self.center) / self.scale) @ self.weights + self.intercept

    def latest(self, prices: pd.DataFrame) -> pd.DataFrame:
        """Outlook for every product that was sold in the last week of the data."""
        last = pd.DataFrame({name: table.iloc[-1] for name, table in features(prices).items()})
        last = last.dropna(subset=["change_4"]).fillna(0)
        price = weekly(prices).iloc[-1].loc[last.index]
        change = self.predict(last)
        return pd.DataFrame({
            "price": price, "change": np.exp(change) - 1, "expected": price * np.exp(change),
            "low": price * np.exp(change + self.limits[0]), "high": price * np.exp(change + self.limits[1]),
        })

    def save(self, path: Path = MODEL_FILE) -> None:
        values = {"columns": self.columns, "center": self.center.tolist(), "scale": self.scale.tolist(),
                  "weights": self.weights.tolist(), "intercept": self.intercept, "limits": self.limits}
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(values, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, path: Path = MODEL_FILE) -> "Outlook":
        return cls(**json.loads(path.read_text(encoding="utf-8")))
