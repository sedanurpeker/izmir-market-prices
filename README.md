# 📊 Cimri Price Analysis Dashboard

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive_Charts-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

This project scrapes product data from specific categories on Cimri.com and performs price analysis on it.
The collected data is stored in a CSV file and presented visually to the user through a Streamlit dashboard.

## 📑 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [Dashboard Tabs](#-dashboard-tabs)
- [Project Structure](#-project-structure)
- [Author](#-author)

## ✨ Features

- **Automated web scraping:** Collects data for laptops, TVs, and mobile phones from Cimri.
- **Data persistence:** Data is saved to `product_list.csv`.
- **Streamlit dashboard:** Price charts, seller comparison, and anomaly detection.
- **Anomaly detection:** Flags unusually low or high prices using the Z-Score method.
- **Excel export:** Download the analysis results as an Excel file.

## 🛠 Tech Stack

| Technology | Purpose |
|---|---|
| **Python 3.9+** | Core language |
| **BeautifulSoup4** | Web scraping |
| **Pandas / NumPy** | Data processing |
| **Plotly Express** | Interactive charts |
| **Streamlit** | Web interface |
| **Requests** | HTTP requests |

## 🚀 Getting Started

1. Install the required libraries:

```bash
pip install -r requirements.txt
```

or

```bash
pip install streamlit pandas plotly beautifulsoup4 requests numpy
```

2. Scrape the data:

```bash
python main.py
```

3. Launch the app:

```bash
streamlit run app.py
```

## 📑 Dashboard Tabs

| Tab | Description |
|---|---|
| **Price Analysis** | Displays the historical price trend of a product on a chart |
| **Seller Competition** | Compares the pricing strategies of different sellers |
| **Anomaly Detection** | Detects unusually large price discrepancies |

## 📂 Project Structure

```
cimri-price-analysis-dashboard/
├── main.py              → Scraper (data collector)
├── app.py               → Streamlit application
├── product_list.csv     → Saved product data
└── README.md
```

## 👤 Author

**Sedanur Peker**
