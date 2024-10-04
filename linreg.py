import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import matplotlib.pyplot as plt
import yfinance as yf
import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import os
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def stock_data():
    data = yf.download("JAYNECOIND.NS", start="2023-07-01", end="2024-09-08",interval="1d")
    data.to_csv("stock.csv")
    df = pd.read_csv('stock.csv', parse_dates=['Date'], index_col='Date')
    return "stock data updated successfully"

def rawmats_data():
    # Path to the chromedriver
    path_to_chromedriver = r'C:\Users\abhim\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe'
    s = Service(path_to_chromedriver)

    # Initialize webdriver
    driver = webdriver.Chrome(service=s, options=Options())

    # Target URL for Iron Ore
    url = 'https://in.investing.com/commodities/iron-ore-62-cfr-futures-historical-data'
    driver.get(url)
    svg_xpath = "//svg[@width='16' and @height='16' and @viewBox='0 0 16 16']"
    wait = WebDriverWait(driver, 10)
        # Wait until the SVG is present in the DOM
    svg_element = wait.until(EC.presence_of_element_located((By.XPATH, svg_xpath)))
    print("SVG element found.")
    e = driver.find_element(By.CLASS_NAME, "class.flex flex-1 items-center gap-3.5 rounded border border-solid border-[#CFD4DA] bg-white px-3.5 py-2 shadow-select !border-[#1256A0]").click()
    print("found element")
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
    return "rawmats data updated successfully"

def predictionmodel():
    # Load data
    iron_ore_data = pd.read_csv('rawmats_combined.csv')
    stock_data = pd.read_csv('stock.csv')

    # Convert 'Date' columns to datetime
    stock_data['Date'] = pd.to_datetime(stock_data['Date'])
    iron_ore_data['Date'] = pd.to_datetime(iron_ore_data['Date'])

    # Merge the datasets on the 'Date' column
    merged_data = pd.merge(iron_ore_data, stock_data, how='inner', on='Date')

    # Features (IronOrePrice) and Target (StockPrice)
    X = merged_data[['Iron Ore Price']]  # Independent variable (Iron Ore Price)
    y = merged_data['Close']             # Dependent variable (Stock Close Price)

    # Apply logarithmic transformation to both X and y
    X_log = np.log(X)   # Log transform the independent variable
    y_log = np.log(y)   # Log transform the dependent variable

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X_log, y_log, test_size=0.2, random_state=42)

    # Initialize and train the linear regression model
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Make predictions for the test set (not the entire dataset)
    y_pred_log = model.predict(X_test)

    # Convert predicted values back from the log scale (exponentiate them)
    y_pred = np.exp(y_pred_log)  # Exponentiate predictions to revert log transformation
    y_test_actual = np.exp(y_test)  # Exponentiate the actual test values

    # Calculate and print the Mean Squared Error (in the original scale)
    mse_log = mean_squared_error(y_test_actual, y_pred)
    rmse_log = np.sqrt(mse_log)
    print(f"Logarithmic Transformed RMSE: {rmse_log}")

    # Make predictions for the entire dataset to plot the time graph
    y_pred_full_log = model.predict(X_log)
    y_pred_full = np.exp(y_pred_full_log)

    # Add predictions to the merged_data DataFrame
    merged_data['Predicted Close'] = y_pred_full

    # Plot the predicted stock prices versus time
    plt.figure(figsize=(14, 7))
    plt.plot(merged_data['Date'], merged_data['Close'], label='Actual Stock Prices', color='blue')
    plt.plot(merged_data['Date'], merged_data['Predicted Close'], label='Predicted Stock Prices', color='red', linestyle='--')
    plt.xlabel('Date')
    plt.ylabel('Stock Price')
    plt.title('Predicted vs Actual Stock Prices Over Time')
    plt.legend()
    plt.grid(True)
    plt.show()
    return "Prediction model created successfully"

print(rawmats_data())
