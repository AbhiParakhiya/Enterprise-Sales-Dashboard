import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime
from sklearn.linear_model import LinearRegression
import numpy as np

# Page Config
st.set_page_config(page_title="Enterprise Sales Dashboard", layout="wide", page_icon="📊")

# Database Connection
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../data/sales.db')

@st.cache_data
def load_data(query):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# --- Sidebar ---
st.sidebar.title("📊 Filter Options")
st.sidebar.markdown("---")

# Load Regions for Filter
regions_df = load_data("SELECT * FROM dim_region")
all_regions = ["All"] + regions_df['RegionName'].tolist()
selected_region = st.sidebar.selectbox("Select Region", all_regions)

# --- Main Layout ---
st.title("🚀 Enterprise Sales Performance & Forecasting")
st.markdown("Real-time insights for strategic decision making.")

# Tabs
tab1, tab2, tab3 = st.tabs(["📋 Executive Overview", "📈 Sales Performance", "🔮 Annual Forecast"])

# --- Tab 1: Executive Overview ---
with tab1:
    st.header("Executive Summary")
    
    # KPIs Query
    kpi_query = """
    SELECT 
        SUM(Revenue) as TotalRevenue,
        COUNT(DISTINCT OrderID) as TotalOrders,
        AVG(Revenue) as AOV,
        SUM(Margin) as TotalMargin
    FROM fact_sales
    """
    
    # Apply Filter logic within Python for simplicity if specific region selected
    # Note: Ideally, we'd filter in SQL, but for this demo, we'll do some basic filtering logic.
    # To do real SQL filtering, we need to join tables.
    
    if selected_region != "All":
        kpi_query = f"""
        SELECT 
            SUM(s.Revenue) as TotalRevenue,
            COUNT(DISTINCT s.OrderID) as TotalOrders,
            AVG(s.Revenue) as AOV,
            SUM(s.Margin) as TotalMargin
        FROM fact_sales s
        JOIN dim_customer c ON s.CustomerID = c.CustomerID
        JOIN dim_region r ON c.RegionID = r.RegionID
        WHERE r.RegionName = '{selected_region}'
        """
        
    kpis = load_data(kpi_query)
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${kpis['TotalRevenue'][0]:,.0f}")
    col2.metric("Total Orders", f"{kpis['TotalOrders'][0]:,.0f}")
    col3.metric("Avg Order Value", f"${kpis['AOV'][0]:,.2f}")
    col4.metric("Total Margin", f"${kpis['TotalMargin'][0]:,.0f}")
    
    st.markdown("---")
    
    # Monthly Trend Line Chart
    trend_query = """
    SELECT 
        strftime('%Y-%m', s.OrderDate) as Month,
        SUM(s.Revenue) as Revenue
    FROM fact_sales s
    JOIN dim_customer c ON s.CustomerID = c.CustomerID
    JOIN dim_region r ON c.RegionID = r.RegionID
    """
    if selected_region != "All":
        trend_query += f" WHERE r.RegionName = '{selected_region}'"
        
    trend_query += " GROUP BY 1 ORDER BY 1"
    
    trend_df = load_data(trend_query)
    
    fig_trend = px.line(trend_df, x='Month', y='Revenue', title='Monthly Revenue Trend', markers=True)
    st.plotly_chart(fig_trend, use_container_width=True)

# --- Tab 2: Sales Performance ---
with tab2:
    st.header(" detailed Sales Analysis")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        # Product Category Performance
        cat_query = """
        SELECT 
            p.Category,
            SUM(s.Revenue) as Revenue
        FROM fact_sales s
        JOIN dim_product p ON s.ProductID = p.ProductID
        JOIN dim_customer c ON s.CustomerID = c.CustomerID
        JOIN dim_region r ON c.RegionID = r.RegionID
        """
        if selected_region != "All":
            cat_query += f" WHERE r.RegionName = '{selected_region}'"
        
        cat_query += " GROUP BY 1 ORDER BY Revenue DESC"
        
        cat_df = load_data(cat_query)
        fig_cat = px.bar(cat_df, x='Category', y='Revenue', color='Category', title='Revenue by Product Category')
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with col_b:
        # Regional Performance (Donut Chart)
        if selected_region == "All":
            reg_query = """
            SELECT 
                r.RegionName,
                SUM(s.Revenue) as Revenue
            FROM fact_sales s
            JOIN dim_customer c ON s.CustomerID = c.CustomerID
            JOIN dim_region r ON c.RegionID = r.RegionID
            GROUP BY 1
            """
            reg_df = load_data(reg_query)
            fig_reg = px.pie(reg_df, names='RegionName', values='Revenue', hole=0.4, title='Revenue Share by Region')
            st.plotly_chart(fig_reg, use_container_width=True)
        else:
            st.info("Select 'All' regions to see regional comparison.")

# --- Tab 3: Forecasting ---
with tab3:
    st.header("🔮 AI Revenue Forecast")
    st.caption("Linear Regression forecast for the next 6 months based on historical data.")
    
    # Run Forecast Logic (Similar to script)
    # Get Monthly Data
    fc_query = """
    SELECT 
        strftime('%Y-%m', OrderDate) as Month,
        SUM(Revenue) as Revenue
    FROM fact_sales
    GROUP BY 1
    ORDER BY 1
    """
    hist_df = load_data(fc_query)
    
    # Process
    hist_df['MonthDate'] = pd.to_datetime(hist_df['Month'])
    hist_df['MonthIndex'] = range(len(hist_df))
    
    X = hist_df[['MonthIndex']]
    y = hist_df['Revenue']
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Future
    last_index = hist_df['MonthIndex'].max()
    future_months = 6
    future_indices = np.array(range(last_index + 1, last_index + future_months + 1)).reshape(-1, 1)
    predicted_revenue = model.predict(future_indices)
    
    last_date = hist_df['MonthDate'].max()
    future_dates = [last_date + pd.DateOffset(months=i) for i in range(1, future_months + 1)]
    
    forecast_df = pd.DataFrame({
        'MonthDate': future_dates,
        'Revenue': predicted_revenue,
        'Type': 'Forecast'
    })
    
    hist_df['Type'] = 'Actual'
    
    # Combine for Plotly
    final_df = pd.concat([hist_df[['MonthDate', 'Revenue', 'Type']], forecast_df])
    
    fig_fc = px.line(final_df, x='MonthDate', y='Revenue', color='Type', 
                     title='6-Month Revenue Forecast', markers=True,
                     color_discrete_map={'Actual': 'blue', 'Forecast': 'red'})
    
    # Add trendline (optional complexity, keeping simple for now)
    
    st.plotly_chart(fig_fc, use_container_width=True)
    
    st.subheader("Forecast Data")
    st.dataframe(forecast_df[['MonthDate', 'Revenue']].style.format({"Revenue": "${:,.2f}"}))

# Footer
st.markdown("---")
st.markdown("Created by **Antigravity** | Enterprise Analytics Division")
