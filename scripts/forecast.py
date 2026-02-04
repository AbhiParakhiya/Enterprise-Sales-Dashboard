import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../data/sales.db')
OUTPUT_DIR = os.path.join(BASE_DIR, '../notebooks') # Saving output to notebooks folder for now or root?
# Let's save to a 'reports' folder or just root 'outputs'
REPORT_DIR = os.path.join(BASE_DIR, '../reports')

if not os.path.exists(REPORT_DIR):
    os.makedirs(REPORT_DIR)

def forecast_sales():
    print("Connecting to database...")
    conn = sqlite3.connect(DB_PATH)
    
    # 1. Get Monthly Aggregated Sales
    query = """
    SELECT 
        strftime('%Y-%m', OrderDate) as Month,
        SUM(Revenue) as Revenue
    FROM fact_sales
    GROUP BY 1
    ORDER BY 1;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # 2. Prepare Data for Regression
    df['MonthDate'] = pd.to_datetime(df['Month'])
    df['MonthIndex'] = range(len(df)) # 0, 1, 2...
    
    X = df[['MonthIndex']]
    y = df['Revenue']
    
    # 3. Train Model (Linear Trend)
    model = LinearRegression()
    model.fit(X, y)
    
    # 4. Forecast Next 6 Months
    last_index = df['MonthIndex'].max()
    future_indices = np.array(range(last_index + 1, last_index + 7)).reshape(-1, 1)
    
    forecast_revenue = model.predict(future_indices)
    
    # Create Future Dates
    last_date = df['MonthDate'].max()
    future_dates = [last_date + pd.DateOffset(months=i) for i in range(1, 7)]
    
    forecast_df = pd.DataFrame({
        'MonthDate': future_dates,
        'Revenue': forecast_revenue,
        'Type': 'Forecast'
    })
    
    df['Type'] = 'Actual'
    
    # Combine
    combined_df = pd.concat([df[['MonthDate', 'Revenue', 'Type']], forecast_df])
    
    print("\nTraining Linear Regression Model...")
    print(f"Intercept: {model.intercept_:,.2f}")
    print(f"Slope (Trend): {model.coef_[0]:,.2f}")
    
    print("\nForecast for Next 6 Months:")
    print(forecast_df[['MonthDate', 'Revenue']].to_string(index=False))
    
    # 5. Visualize
    plt.figure(figsize=(10, 6))
    plt.plot(df['MonthDate'], df['Revenue'], marker='o', label='Actual Sales')
    plt.plot(forecast_df['MonthDate'], forecast_df['Revenue'], marker='x', linestyle='--', color='red', label='Forecast')
    
    # Add trend line for actuals to see fit
    trend_vals = model.predict(X)
    plt.plot(df['MonthDate'], trend_vals, linestyle=':', color='green', label='Trend Line', alpha=0.5)
    
    plt.title('Sales Revenue Forecast (Next 6 Months)')
    plt.xlabel('Date')
    plt.ylabel('Revenue')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    
    output_path = os.path.join(REPORT_DIR, 'revenue_forecast.png')
    plt.savefig(output_path)
    print(f"\nForecast plot saved to: {output_path}")

if __name__ == "__main__":
    forecast_sales()
