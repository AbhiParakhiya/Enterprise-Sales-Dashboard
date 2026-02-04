# Enterprise Sales Performance & Forecasting Dashboard

## 1. Project Introduction (Business Context)
A mid-sized enterprise wants to improve revenue predictability and operational efficiency. Leadership, finance, and marketing teams struggle with fragmented data sources, delayed reporting, and lack of forward-looking insights.

**Objective:** Build a centralized analytics solution that delivers Real-time KPIs, Performance insights, and Sales forecasting for strategic planning.

## 2. Business Objectives
- Track sales performance KPIs across regions and products.
- Identify revenue trends and seasonality.
- Forecast next-quarter revenue.
- Support data-driven decision making for stakeholders.

## 3. Dataset & Data Sources
Synthetic data simulating a realistic enterprise environment:
- **fact_sales**: Order-level sales data (10,000 transactions)
- **dim_customer**: Customer demographics & segments (500 customers)
- **dim_product**: Product category & pricing (50 products)
- **dim_region**: Geography & sales territories
- **fact_targets**: Monthly revenue targets

## 4. Technical Architecture
- **Data Storage**: SQLite (Star Schema)
- **Data Generation**: Python (Faker, Pandas)
- **Analysis**: SQL (KPIs, Aggregations)
- **Forecasting**: Python (Linear Regression)

## 5. Implementation Steps
1.  **Data Generation**: Run `scripts/generate_data.py` to create synthetic CSV datasets in `data/`.
2.  **Database Setup**: Run `scripts/init_db.py` to create the SQLite database and load the CSVs.
3.  **Analysis**: Run `scripts/run_analysis.py` to execute SQL queries and view KPI reports.
4.  **Forecasting**: Run `scripts/forecast.py` to generate revenue forecasts and visualizations (saved to `reports/`).

## 6. Key Outcomes
- **Real-time KPIs**: Revenue, Growth %, AOV, Retention.
- **Strategic Insights**: Identified high-performing regions and product margins.
- **Forecasting**: Provided 6-month revenue projection with trend analysis.

## 7. Tools Used
- **Python**: Data processing, Forecasting (Pandas, Scikit-learn)
- **SQL**: Data modeling, Analysis (SQLite)
- **Visualization**: Matplotlib (Forecast plots)

## How to Run
```bash
# Install dependencies
pip install pandas faker numpy scikit-learn matplotlib

# Generate Data
python scripts/generate_data.py

# Initialize Database
python scripts/init_db.py

# Run Analysis
python scripts/run_analysis.py

# Generate Forecast
python scripts/forecast.py

# Launch Dashboard
streamlit run dashboard/app.py
```

## 8. Interactive Dashboard
The project includes a web-based dashboard built with **Streamlit**.
- **Features**: Executive Overview, Regional & Product Analysis, Interactive Forecasting.
- **Run Locally**: `streamlit run dashboard/app.py`
- **Deployment**: See [DEPLOYMENT.md](DEPLOYMENT.md) for instructions on deploying to the cloud.
