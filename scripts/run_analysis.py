import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../data/sales.db')

def run_query(query, conn):
    return pd.read_sql_query(query, conn)

def run_analysis():
    print("Connecting to database...")
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    
    print("\n--- KPI: Top Level Metrics ---")
    q1 = """
    SELECT 
        COUNT(DISTINCT OrderID) as TotalOrders,
        SUM(Revenue) as TotalRevenue,
        AVG(Revenue) as AOV,
        SUM(Margin) as TotalMargin
    FROM fact_sales;
    """
    df1 = run_query(q1, conn)
    print(df1.to_string(index=False))
    
    print("\n--- KPI: Monthly Revenue & Growth (Last 5 Months) ---")
    q2 = """
    WITH MonthlySales AS (
        SELECT 
            strftime('%Y-%m', OrderDate) as SalesMonth,
            SUM(Revenue) as Revenue
        FROM fact_sales
        GROUP BY 1
    )
    SELECT 
        SalesMonth,
        Revenue,
        ROUND((Revenue - LAG(Revenue) OVER (ORDER BY SalesMonth)) / LAG(Revenue) OVER (ORDER BY SalesMonth) * 100, 2) as GrowthPercent
    FROM MonthlySales
    ORDER BY SalesMonth DESC
    LIMIT 5;
    """
    df2 = run_query(q2, conn)
    print(df2.to_string(index=False))
    
    print("\n--- Analysis: Product Category Performance ---")
    q3 = """
    SELECT 
        p.Category,
        SUM(s.Revenue) as Revenue,
        SUM(s.Margin) as Margin,
        ROUND((SUM(s.Margin) / SUM(s.Revenue)) * 100, 1) as MarginPct
    FROM fact_sales s
    JOIN dim_product p ON s.ProductID = p.ProductID
    GROUP BY 1
    ORDER BY Margin DESC;
    """
    df3 = run_query(q3, conn)
    print(df3.to_string(index=False))

    print("\n--- Analysis: Regional Performance (Actual vs Target) - Recent Month ---")
    # Note: Using logic to join Customer for Region
    q4 = """
    WITH RegionalSales AS (
        SELECT 
            r.RegionName,
            strftime('%Y-%m', s.OrderDate) as Month,
            SUM(s.Revenue) as Actual
        FROM fact_sales s
        JOIN dim_customer c ON s.CustomerID = c.CustomerID
        JOIN dim_region r ON c.RegionID = r.RegionID
        GROUP BY 1, 2
    ),
    RegionalTargets AS (
        SELECT 
            r.RegionName,
            strftime('%Y-%m', t.Month) as Month,
            SUM(t.RevenueTarget) as Target
        FROM fact_targets t
        JOIN dim_region r ON t.RegionID = r.RegionID
        GROUP BY 1, 2
    )
    SELECT 
        rs.RegionName,
        rs.Month,
        ROUND(rs.Actual, 0) as Actual,
        ROUND(rt.Target, 0) as Target,
        ROUND(rs.Actual - rt.Target, 0) as Variance,
        ROUND((rs.Actual - rt.Target)/rt.Target * 100, 1) as VarPct
    FROM RegionalSales rs
    JOIN RegionalTargets rt ON rs.RegionName = rt.RegionName AND rs.Month = rt.Month
    ORDER BY rs.Month DESC, rs.RegionName
    LIMIT 4; 
    """
    # Just showing last month for each region
    df4 = run_query(q4, conn)
    print(df4.to_string(index=False))
    
    conn.close()

if __name__ == "__main__":
    run_analysis()
