"""Download the wholesale prices of the Izmir fruit and vegetable market.

The data is published by Izmir Metropolitan Municipality under CC BY 4.0.
Past years are CSV files. The days of this year come from the daily web service.
The program can be stopped and started again: days that are already saved are not requested twice.
"""

import json
import time
import zipfile
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PORTAL = "https://acikveri.bizizmir.com/api/3/action/package_show?id=sebze-ve-meyve-hal-fiyatlari"
DAILY = "https://openapi.izmir.bel.tr/api/ibb/halfiyatlari/sebzemeyve/"
NAME = "hal-price-tracker/1.0 (+https://github.com/sedanurpeker/izmir-market-prices)"
RAW = Path(__file__).resolve().parent / "data" / "raw"
FIRST_DAILY = date(2026, 1, 1)
PAUSE = 0.5  # seconds between two requests, so that the public service is not overloaded
TRIES = 3


def get(url: str) -> bytes:
    """Download one address. An empty answer means that there is no data, for example on a Sunday."""
    for attempt in range(1, TRIES + 1):
        time.sleep(PAUSE * attempt)
        try:
            with urlopen(Request(url, headers={"User-Agent": NAME}), timeout=60) as response:
                return response.read()
        except HTTPError as error:
            if error.code == 404:
                return b""
            if attempt == TRIES:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == TRIES:
                raise
    return b""


def save(path: Path, content: bytes) -> None:
    """Write to a temporary file first, so that a stopped download never leaves half a file."""
    temporary = path.with_suffix(".part")
    temporary.write_bytes(content)
    temporary.replace(path)


def download_years() -> None:
    resources = json.loads(get(PORTAL))["result"]["resources"]
    for resource in resources:
        year = resource["name"][:4]
        path = RAW / f"{year}.csv"
        if resource["format"] != "CSV" or not year.isdigit() or path.exists():
            continue
        content = get(resource["url"])
        save(path, content)
        print(f"{year}: {len(content) / 1024:,.0f} KB")


def download_days(last: date) -> None:
    folder = RAW / "days"
    folder.mkdir(exist_ok=True)
    day, saved = FIRST_DAILY, 0
    while day <= last:
        path = folder / f"{day}.json"
        if not path.exists():
            content = get(DAILY + day.isoformat()).strip()
            save(path, content or b"{}")
            saved += 1
            if saved % 25 == 0:
                print(f"{day} is saved")
        day += timedelta(days=1)
    print(f"{saved} new days")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    download_years()
    download_days(date.today() - timedelta(days=1))
    package = RAW.parent / "hal-verisi.zip"
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(RAW.rglob("*")):
            if path.suffix in (".csv", ".json"):
                archive.write(path, path.relative_to(RAW))
    print(f"Ready: {package}")


if __name__ == "__main__":
    main()
