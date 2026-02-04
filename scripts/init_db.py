import sqlite3
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../data/sales.db')
SQL_SCHEMA_PATH = os.path.join(BASE_DIR, '../sql/schema.sql')
DATA_DIR = os.path.join(BASE_DIR, '../data')

def init_db():
    print("Initializing Database...")
    
    # Connect to SQLite
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Execute Schema
    with open(SQL_SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()
        cursor.executescript(schema_sql)
        print("Schema created successfully.")
        
    # Load Data
    print("Loading data into tables...")
    
    # Map CSVs to Tables
    data_mappings = [
        ('regions.csv', 'dim_region'),
        ('products.csv', 'dim_product'),
        ('customers.csv', 'dim_customer'),
        ('sales_transactions.csv', 'fact_sales'),
        ('targets.csv', 'fact_targets')
    ]
    
    for csv_file, table_name in data_mappings:
        csv_path = os.path.join(DATA_DIR, csv_file)
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            # Ensure dates are parsed correctly if needed, but SQLite handles strings well for dates in YYYY-MM-DD
            df.to_sql(table_name, conn, if_exists='replace', index=False) # 'replace' to overwrite if we re-run
            print(f"Loaded {len(df)} rows into {table_name}")
        else:
            print(f"Warning: {csv_file} not found!")
            
    conn.commit()
    conn.close()
    print("Database initialization complete!")

if __name__ == "__main__":
    init_db()
