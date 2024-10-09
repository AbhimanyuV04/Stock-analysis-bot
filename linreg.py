import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
import matplotlib.pyplot as plt
import yfinance as yf

def stock_data():
    data = yf.download("JAYNECOIND.NS", start="2024-09-06", end="2024-10-04", interval="1d")
    data.to_csv("stock.csv")
    df = pd.read_csv('stock.csv', parse_dates=['Date'], index_col='Date')
    return "Stock data updated successfully"

def predictionmodel():
    # Load all datasets
    iron_ore_data = pd.read_csv('iron_ore_data.csv')
    stock_data = pd.read_csv('stock.csv')
    coal_data = pd.read_csv('coking_coal_data.csv')

    # Print columns of the datasets
    print("Iron Ore Data Columns:", iron_ore_data.columns)
    print("Stock Data Columns:", stock_data.columns)
    print("Coking Coal Data Columns:", coal_data.columns)

    # Convert 'Date' columns to datetime in all datasets
    iron_ore_data['Date'] = pd.to_datetime(iron_ore_data['Date'])
    stock_data['Date'] = pd.to_datetime(stock_data['Date'])
    coal_data['Date'] = pd.to_datetime(coal_data['Date'])

    # Remove whitespace from column names
    iron_ore_data.columns = iron_ore_data.columns.str.strip()
    stock_data.columns = stock_data.columns.str.strip()
    coal_data.columns = coal_data.columns.str.strip()

    # Remove commas from numeric columns and convert them to float
    iron_ore_data['Iron Ore Price'] = iron_ore_data['Iron Ore Price'].replace({',': ''}, regex=True).astype(float)
    coal_data['Coking Coal Price'] = coal_data['Coking Coal Price'].replace({',': ''}, regex=True).astype(float)

    # Merge datasets on 'Date'
    merged_data = pd.merge(iron_ore_data, stock_data, how='inner', on='Date')
    merged_data = pd.merge(merged_data, coal_data[['Date', 'Coking Coal Price']], how='inner', on='Date')

    # Print the merged data columns
    print("Merged Data Columns:", merged_data.columns)

    # Check if merged data contains necessary columns
    if 'Iron Ore Price' not in merged_data.columns or 'Close' not in merged_data.columns or 'Coking Coal Price' not in merged_data.columns:
        print("Merged data does not contain necessary columns.")
        return

    # Use the 'Iron Ore Price' and 'Coking Coal Price' as independent variables (X)
    X = merged_data[['Iron Ore Price', 'Coking Coal Price']]

    # Use the 'Close' price from stock data as the dependent variable (y)
    y = merged_data['Close']

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test, dates_train, dates_test = train_test_split(
        X, y, merged_data['Date'], test_size=0.2, random_state=42)

    # Initialize and train the Gradient Boosting model
    model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)
    model.fit(X_train, y_train)

    # Make predictions on the test set
    y_pred = model.predict(X_test)

    # Calculate and print Mean Absolute Error (MAE)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"Mean Absolute Error: {mae}")

    # Sort the test results by dates for proper plotting
    sorted_indices = np.argsort(dates_test.values)  # Get the indices that would sort dates_test
    dates_test_sorted = dates_test.values[sorted_indices]  # Sort dates as a NumPy array
    y_test_sorted = y_test.iloc[sorted_indices]  # Sort actual prices
    y_pred_sorted = y_pred[sorted_indices]  # Sort predicted prices

    # Plot actual vs predicted stock prices with Date on the x-axis
    plt.figure(figsize=(12, 6))
    plt.plot(dates_test_sorted, y_test_sorted, color='blue', marker='o', label='Actual Close Prices')  # Actual prices
    plt.plot(dates_test_sorted, y_pred_sorted, color='red', label='Predicted Close Prices')  # Predicted prices
    plt.xlabel('Date')
    plt.ylabel('Stock Close Price')
    plt.title('Actual vs Predicted Stock Prices')
    plt.xticks(rotation=45)  # Rotate date labels for better readability
    plt.legend()
    plt.tight_layout()  # Adjust layout to prevent clipping
    plt.show()

# Call the functions
stock_data()  # Make sure to call this function before predictionmodel() to download data
predictionmodel()
