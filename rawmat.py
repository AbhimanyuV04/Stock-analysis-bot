import pandas as pd
import numpy as np
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import os
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import csv
import yfinance as yf

# Path to the chromedriver
path_to_chromedriver = r'C:\Users\abhim\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe'
s = Service(path_to_chromedriver)

# Initialize webdriver
driver = webdriver.Chrome(service=s, options=Options())

# Target URL for Iron Ore
url = 'https://in.investing.com/commodities/iron-ore-62-cfr-futures-historical-data'
driver.get(url)

# Wait until the table is loaded
WebDriverWait(driver, 30).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "table.freeze-column-w-1.w-full.overflow-x-auto.text-xs.leading-4"))
)

# Find the table and extract data
table = driver.find_element(By.CSS_SELECTOR, "table.freeze-column-w-1.w-full.overflow-x-auto.text-xs.leading-4")

# Extract headers and replace "Price" with "Iron Ore Price"
headers = [header.text for header in table.find_elements(By.TAG_NAME, "th")]
headers = [header.replace("Price", "Iron Ore Price") for header in headers]

# Extract rows
rows = table.find_elements(By.TAG_NAME, "tr")[1:]  # Skip the header row

# Store iron ore data in a list of dictionaries
iron_ore_data = []
for row in rows:
    cells = row.find_elements(By.TAG_NAME, "td")
    data = [cell.text.strip() for cell in cells]
    iron_ore_data.append(data)

# Convert iron ore data to DataFrame
iron_ore_df = pd.DataFrame(iron_ore_data, columns=headers)
iron_ore_df['Date'] = pd.to_datetime(iron_ore_df['Date'], errors='coerce')
iron_ore_df.set_index('Date', inplace=True)

# Check if iron_ore_df contains data
print("Iron Ore Data: ")
print(iron_ore_df.head())

# Close the browser after scraping iron ore data
driver.quit()

# Download coal data using yfinance
coal_data = yf.download("COALINDIA.NS", start="2023-07-01", end="2024-09-08", interval="1d")
coal_data = coal_data[['Close']]  # Keep only the closing price
coal_data.rename(columns={'Close': 'Coal Price'}, inplace=True)
# Check if coal_data contains data
print("Coal Data: ")
print(coal_data.head())

# Merge iron ore and coal data on 'Date'
merged_data = pd.merge(iron_ore_df, coal_data, on='Date', how='inner')

# Check if merged_data contains data
if not merged_data.empty:
    # Save the merged data to CSV
    merged_data.to_csv("rawmats_combined.csv")
    print("Data merged and saved to CSV.")
else:
    print("Merged data is empty, nothing to save.")

# Display the merged data
print("Merged Data: ")
print(merged_data.head())

# Get the absolute path of the CSV file
absolute_path = os.path.abspath("rawmats_combined.csv")
print("CSV saved at: " + absolute_path)
