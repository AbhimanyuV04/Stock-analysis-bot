import numpy as np
import yfinance as yf
import pandas as pd
import csv

data = yf.download("JAYNECOIND.NS", start="2023-07-01", end="2024-09-08",interval="1d")
data.to_csv("stock.csv")
df = pd.read_csv('stock.csv', parse_dates=['Date'], index_col='Date')
print(df.head())
