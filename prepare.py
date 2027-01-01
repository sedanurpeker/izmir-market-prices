"""Make data/prices.csv.gz from the files that collect.py downloaded."""

from collect import RAW
from market.clean import clean, read_all
from market.database import PRICES_FILE


def main() -> None:
    prices = clean(read_all(RAW), report=print)
    prices.to_csv(PRICES_FILE, index=False, date_format="%Y-%m-%d", lineterminator="\n", compression={"method": "gzip", "mtime": 0})
    print(f"{len(prices):,} prices from {prices['day'].min():%Y-%m-%d} to {prices['day'].max():%Y-%m-%d}")


if __name__ == "__main__":
    main()
