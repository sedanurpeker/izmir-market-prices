"""Test the price outlook on the last two years and save the model."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

from market.database import PRICES_FILE
from market.forecast import WEEKS, Outlook, training_table

MODELS = Path(__file__).resolve().parent / "models"
TEST_START = pd.Timestamp("2025-01-01")
COVERAGE = 0.8


def errors(change: np.ndarray, expected: np.ndarray) -> dict:
    share = np.abs(np.exp(expected - change) - 1)
    moved = change != 0
    return {
        "mape": 100 * share.mean(), "rmse_log": np.sqrt(np.mean((expected - change) ** 2)),
        "direction": 100 * np.mean(np.sign(expected[moved]) == np.sign(change[moved])),
    }


def fit(table: pd.DataFrame, limits=(0.0, 0.0)) -> Outlook:
    columns = [name for name in table if name not in ("week", "product", "change")]
    center, scale = table[columns].mean(), table[columns].std()
    ridge = Ridge(10).fit((table[columns] - center) / scale, table["change"])
    return Outlook(columns, center, scale, ridge.coef_, ridge.intercept_, limits)


def past_errors(table: pd.DataFrame, years: int = 5) -> np.ndarray:
    """Errors of the last years. For each year the model knows only the weeks before it."""
    last, parts = table["week"].max(), []
    for year in range(years, 0, -1):
        start, end = last - pd.DateOffset(years=year), last - pd.DateOffset(years=year - 1)
        known = table[table["week"] <= start - pd.Timedelta(weeks=WEEKS)]
        asked = table[(table["week"] > start) & (table["week"] <= end)]
        parts.append(asked["change"].to_numpy() - fit(known).predict(asked))
    return np.concatenate(parts)


def main() -> None:
    prices = pd.read_csv(PRICES_FILE, parse_dates=["day"])
    rows = []
    for weeks in (1, WEEKS):
        table = training_table(prices, weeks)
        # The last training target must end before the test starts.
        known = table[table["week"] + pd.Timedelta(weeks=weeks) < TEST_START]
        test = table[table["week"] >= TEST_START]
        ridge, change = fit(known), test["change"].to_numpy()
        boosting = HistGradientBoostingRegressor(
            loss="absolute_error", learning_rate=0.03, max_iter=300, max_leaf_nodes=15, min_samples_leaf=100, random_state=42
        ).fit(known[ridge.columns], known["change"])
        for name, expected in (
            ("Same price", np.zeros(len(test))), ("Season only", test["season"].to_numpy()),
            ("Ridge regression", ridge.predict(test)), ("Gradient boosting", boosting.predict(test[ridge.columns])),
        ):
            rows.append({"weeks": weeks, "model": name, "tests": len(test), **errors(change, expected)})
        if weeks == WEEKS:
            tail = (1 - COVERAGE) / 2
            limits = np.quantile(past_errors(known), [tail, 1 - tail])
            inside = np.mean((change >= ridge.predict(test) + limits[0]) & (change <= ridge.predict(test) + limits[1]))
            print(f"Real prices inside the {COVERAGE:.0%} range: {inside:.1%}")
            # For the app the tested method is trained again with all weeks.
            fit(table, np.quantile(past_errors(table), [tail, 1 - tail])).save()
    results = pd.DataFrame(rows)
    results["direction"] = results["direction"].where(results["model"] != "Same price")
    print(results.round(3).to_string(index=False))
    results.to_csv(MODELS / "results.csv", index=False, float_format="%.4f")
    (MODELS / "summary.json").write_text(f'{{"inside_range": {inside:.4f}, "coverage": {COVERAGE}}}\n', encoding="utf-8")


if __name__ == "__main__":
    main()
