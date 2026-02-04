-- Star Schema DDL for Enterprise Sales Dashboard

-- Dimension: Region
CREATE TABLE IF NOT EXISTS dim_region (
    RegionID INTEGER PRIMARY KEY,
    RegionName TEXT,
    Manager TEXT
);

-- Dimension: Product
CREATE TABLE IF NOT EXISTS dim_product (
    ProductID INTEGER PRIMARY KEY,
    ProductName TEXT,
    Category TEXT,
    Price REAL,
    Cost REAL
);

-- Dimension: Customer
CREATE TABLE IF NOT EXISTS dim_customer (
    CustomerID INTEGER PRIMARY KEY,
    CustomerName TEXT,
    Segment TEXT,
    RegionID INTEGER,
    SignupDate DATE,
    FOREIGN KEY (RegionID) REFERENCES dim_region(RegionID)
);

-- Fact: Sales Transactions
CREATE TABLE IF NOT EXISTS fact_sales (
    OrderID INTEGER PRIMARY KEY,
    OrderDate DATE,
    CustomerID INTEGER,
    ProductID INTEGER,
    Quantity INTEGER,
    Revenue REAL,
    Cost REAL,
    Margin REAL,
    FOREIGN KEY (CustomerID) REFERENCES dim_customer(CustomerID),
    FOREIGN KEY (ProductID) REFERENCES dim_product(ProductID)
);

-- Fact/Target: Monthly Targets
CREATE TABLE IF NOT EXISTS fact_targets (
    Month DATE,
    RegionID INTEGER,
    RevenueTarget REAL,
    FOREIGN KEY (RegionID) REFERENCES dim_region(RegionID)
);

-- Indexing for performance
CREATE INDEX IF NOT EXISTS idx_sales_date ON fact_sales(OrderDate);
CREATE INDEX IF NOT EXISTS idx_sales_customer ON fact_sales(CustomerID);
CREATE INDEX IF NOT EXISTS idx_sales_product ON fact_sales(ProductID);
