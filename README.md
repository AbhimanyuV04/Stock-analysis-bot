# Stock Analysis Bot — Steel Industry (Midcap)

A data-driven stock price prediction tool focused on **Indian midcap steel stocks**. The bot scrapes commodity prices for key raw materials (iron ore and coking coal), merges them with historical stock data, and trains a machine learning model to predict stock closing prices.

---

## Overview

Steel companies' stock prices are heavily influenced by the cost of their primary raw materials — **iron ore** and **coking coal**. This project:

1. **Scrapes** live iron ore and coking coal futures price data from [Investing.com](https://in.investing.com)
2. **Downloads** historical stock price data via Yahoo Finance (`yfinance`)
3. **Merges** the datasets on date to build a combined feature set
4. **Trains** a Gradient Boosting Regressor to predict stock closing prices from raw material prices
5. **Visualises** actual vs predicted closing prices on a date-aligned chart

The target stock used during development is **Jay NeCo Industries Ltd** (`JAYNECOIND.NS` on NSE).

---

## Project Structure

```
Stock-analysis-bot/
│
├── scraping.py          # Scrapes iron ore futures data from Investing.com
├── scrapingcoal.py      # Scrapes coking coal futures data from Investing.com
├── rawmat.py            # Merges iron ore (scraped) + coal (yfinance) data
├── linreg.py            # Main prediction model (Gradient Boosting Regressor)
├── trial.py             # Quick utility script to download stock data via yfinance
│
├── iron_ore_data.csv    # Scraped iron ore price data (output of scraping.py)
├── coking_coal_data.csv # Scraped coking coal price data (output of scrapingcoal.py)
├── rawmats_combined.csv # Merged raw materials dataset (output of rawmat.py)
├── stock.csv            # Historical stock price data (output of trial.py / linreg.py)
│
└── factors              # Research notes: factors affecting steel midcap stocks
```

---

## Scripts

### `scraping.py` — Iron Ore Data Scraper
Uses **Selenium** with ChromeDriver to navigate the Investing.com iron ore 62% CFR futures historical data page, extract the price table, and save it to `iron_ore_data.csv`.

**Output columns:** `Date`, `Iron Ore Price`, `Open`, `High`, `Low`, `Vol.`, `Change %`

### `scrapingcoal.py` — Coking Coal Data Scraper
Same approach as `scraping.py` but targets the coking coal futures page on Investing.com. Saves to `coking_coal_data.csv`.

**Output columns:** `Date`, `Coking Coal Price`, `Open`, `High`, `Low`, `Vol.`, `Change %`

### `rawmat.py` — Raw Materials Merger
Combines iron ore data (scraped from Investing.com) with coal price data downloaded via **yfinance** (`COALINDIA.NS`). Merges both datasets on `Date` (inner join) and saves the result to `rawmats_combined.csv`.

### `linreg.py` — Prediction Model
The core modelling script. It:
- Downloads fresh stock price data for `JAYNECOIND.NS` via `yfinance`
- Loads `iron_ore_data.csv`, `stock.csv`, and `coking_coal_data.csv`
- Merges all three datasets on `Date`
- Uses **Iron Ore Price** and **Coking Coal Price** as input features (`X`)
- Uses the stock **Close** price as the target (`y`)
- Trains a **Gradient Boosting Regressor** (`n_estimators=100`, `learning_rate=0.1`, `max_depth=3`)
- Evaluates the model with **Mean Absolute Error (MAE)**
- Plots **actual vs predicted** closing prices over time using Matplotlib

### `trial.py` — Quick Stock Download
A standalone utility that downloads OHLCV stock data from Yahoo Finance (`513361.BO`) and saves it to `stock.csv`.

---

## Factors Considered

The `factors` file documents the key variables identified as influencing steel midcap stock prices:

| # | Factor | Status |
|---|--------|--------|
| 1 | Raw material prices (iron ore, coking coal) | ✅ Implemented |
| 2 | Government policies | NLP (planned) |
| 3 | Import/Export data (global & local) | Planned |
| 4 | Inflation rates | Planned |
| 5 | Exchange rates | Planned |
| 6 | Bank interest rates on loans | Planned |
| 7 | Political events | NLP (planned) |
| 8 | Investor & consumer sentiment | NLP (planned) |
| 9 | Competition (e.g., JSW Steel) | Planned |
| 10 | Company internal financials | Planned |

---

## Prerequisites

- Python 3.8+
- Google Chrome + matching [ChromeDriver](https://chromedriver.chromium.org/downloads)

### Python Dependencies

```bash
pip install pandas numpy selenium yfinance scikit-learn matplotlib
```

---

## Setup & Usage

### 1. Update the ChromeDriver path

In `scraping.py`, `scrapingcoal.py`, and `rawmat.py`, update this line to match your local ChromeDriver location:

```python
path_to_chromedriver = r'C:\path\to\chromedriver.exe'
```

### 2. Scrape raw material data

```bash
python scraping.py       # Generates iron_ore_data.csv
python scrapingcoal.py   # Generates coking_coal_data.csv
```

### 3. (Optional) Merge raw materials

```bash
python rawmat.py         # Generates rawmats_combined.csv
```

### 4. Run the prediction model

```bash
python linreg.py
```

This will download fresh stock data, train the Gradient Boosting model, print the MAE, and display an actual-vs-predicted price chart.

---

## Model Details

| Parameter | Value |
|-----------|-------|
| Algorithm | Gradient Boosting Regressor |
| Features | Iron Ore Price, Coking Coal Price |
| Target | Stock Close Price |
| Train/Test Split | 80% / 20% |
| Estimators | 100 |
| Learning Rate | 0.1 |
| Max Depth | 3 |
| Evaluation Metric | Mean Absolute Error (MAE) |

---

## Notes

- The Investing.com scraper relies on a specific CSS selector for the data table. If the site layout changes, the selector may need to be updated.
- Date formats differ between data sources (Investing.com uses `"Oct 04, 2024"` or `DD-MM-YY`, while yfinance uses `YYYY-MM-DD`). The model handles this via `pd.to_datetime` with `errors='coerce'`.
- The current implementation uses a small date window (~1 month) for the stock data. Expanding this window may improve model accuracy.
