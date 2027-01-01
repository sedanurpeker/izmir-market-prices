"""Which months are cheap for a product? Inflation must not decide this, so each price is compared with its own year."""

import pandas as pd

YEARS = 10


def weekly(prices: pd.DataFrame) -> pd.DataFrame:
    """Last price of each week. One row for each week and one column for each product."""
    wide = prices.pivot(index="day", columns="product", values="price")
    return wide.resample("W-SAT").last()


def month_indexes(prices: pd.DataFrame) -> pd.DataFrame:
    """Price of each month compared with the usual price of the year: 0.8 means 20% cheaper.

    Months in which the product is normally not sold stay empty.
    """
    table = weekly(prices)
    # The average of the 53 weeks around a week moves with inflation, so dividing by it removes inflation.
    usual = table.rolling(53, center=True, min_periods=12).mean()
    last_years = table.index >= table.index.max() - pd.DateOffset(years=YEARS)
    relative = (table / usual)[last_years]
    months = relative.groupby(relative.index.month).median()
    share = relative.notna().groupby(relative.index.month).mean()
    return months.where(share >= 0.4).T
