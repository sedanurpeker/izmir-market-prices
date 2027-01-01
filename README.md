# Izmir Market Prices

[![CI](https://github.com/sedanurpeker/izmir-market-prices/actions/workflows/ci.yml/badge.svg)](https://github.com/sedanurpeker/izmir-market-prices/actions/workflows/ci.yml)

Shows in which months fruit and vegetables are cheap, with 20 years of daily prices from the wholesale market of Izmir, Türkiye. The app has a price calendar for 44 products, the price history and a four-week outlook.

![Price calendar with the cheap and expensive months of each product](docs/app.png)

## Data

232,586 prices from 2 January 2006 to 31 December 2026, published as open data by Izmir Metropolitan Municipality. The program reads three formats: yearly tables, a printed report for 2025 and a daily web service for 2026.

| Problem | Solution |
|---|---|
| Products change their names, such as four names for potatoes | The names are joined, and the price was checked at every change |
| The 2025 file is a report with two products side by side | A separate reader for this format |
| Whole bulletins with wrong prices, such as 6 March 2016 | 178 short jumps are removed if the prices before and after agree |
| `BİBER  SİVRİ` and `BIBER SIVRI` are the same product | Letters and spaces are made equal |

## The calendar and inflation

The price of tomatoes rose from 1 TL to 100 TL in this period, so prices of different years cannot be compared directly. Each weekly price is therefore divided by the average of the 53 weeks around it. The calendar shows the median of this value for each month of the last ten years: −38 means 38% cheaper than the usual price of the year. The colours show the difference, and the number appears when the pointer is on the row.

## Price outlook

Models were tested on 2025 and 2026 and learned only from the years before. They were compared with a simple rule: the price stays the same.

| Time | Same price | Season only | Ridge regression | Gradient boosting |
|---|---|---|---|---|
| One week | 8.3% | 9.5% | 9.5% | 8.3% |
| **Four weeks** | 21.4% | 21.1% | **20.5%** | 19.9% |

![Average error of each model for one and four weeks](docs/results.png)

- **One week:** no model is clearly better than "the price stays the same", because most prices do not change from one day to the next. The app therefore gives no weekly forecast.
- **Four weeks:** the season helps a little. Ridge regression has a 10% smaller squared error (RMSE of the log price) than the simple rule and finds the right direction in 66% of the changes.
- 76% of the real prices were inside the range that was made for 80%, so the range is slightly too narrow.

Gradient boosting has a slightly smaller average error. The app uses Ridge regression because it has the smallest squared error, a better direction and can be saved as a small JSON file with one weight for each of its ten inputs.

## App

![Details of a product: earlier prices, price history and outlook](docs/details.png)

![The calendar in dark mode](docs/dark.png)

| File | Content |
|---|---|
| `collect.py` | Downloads the files and the daily prices, and continues where it stopped |
| `prepare.py`, `market/clean.py` | Reads the three formats and makes one clean table |
| `market/schema.sql`, `market/database.py` | SQLite database with checks and a view for the newest prices |
| `market/seasons.py` | Cheap and expensive months |
| `market/forecast.py`, `train.py` | Four-week outlook and its test |
| `app.py`, `web/` | FastAPI and the page (HTML, CSS and JavaScript without a framework) |

## Run locally

Requires Python 3.11 or later. The commands are for Windows Command Prompt.

```bash
git clone https://github.com/sedanurpeker/izmir-market-prices.git
cd izmir-market-prices
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m uvicorn app:app
```

Open http://127.0.0.1:8000 in the browser. The API documentation is at http://127.0.0.1:8000/docs.

Get the newest prices. The first run takes some minutes, because the program waits between two requests:

```bash
python collect.py
python prepare.py
```

Train the outlook again and run the tests:

```bash
python -m pip install -r requirements-dev.txt
python train.py
python -m pytest
```

## Limitations

- These are wholesale prices of one market. Shop prices are higher.
- The price is the middle of the lowest and highest price of the day. The data has no sales amounts.
- The outlook does not know the weather, transport costs or imports.

## Data source

[Sebze ve Meyve Hal Fiyatları](https://acikveri.bizizmir.com/tr/dataset/sebze-ve-meyve-hal-fiyatlari), Izmir Metropolitan Municipality Open Data Portal, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Product names were joined, wrong prices were removed and 44 products were selected.

## AI assistance

AI tools were used for the interface design and for parts of the code.

## License

The code is licensed under [MIT](LICENSE). The fonts Fraunces and Manrope are licensed under the SIL Open Font License; the license files are in `web/fonts`.
