import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

# Initialize Faker
fake = Faker()
Faker.seed(42)  # For reproducibility
np.random.seed(42)

# Configuration
NUM_CUSTOMERS = 500
NUM_PRODUCTS = 50
NUM_TRANSACTIONS = 10000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 12, 31)

DATA_DIR = '../data'
os.makedirs(DATA_DIR, exist_ok=True)

def generate_regions():
    print("Generating Regions...")
    regions_data = [
        {'RegionID': 1, 'RegionName': 'North America', 'Manager': 'Sarah Thompson'},
        {'RegionID': 2, 'RegionName': 'Europe', 'Manager': 'Jean-Luc Picard'},
        {'RegionID': 3, 'RegionName': 'Asia Pacific', 'Manager': 'Wei Chen'},
        {'RegionID': 4, 'RegionName': 'Latin America', 'Manager': 'Mateo Silva'}
    ]
    df = pd.DataFrame(regions_data)
    df.to_csv(f'{DATA_DIR}/regions.csv', index=False)
    return df

def generate_products():
    print("Generating Products...")
    categories = ['Software', 'Hardware', 'Services', 'Consulting']
    products = []
    
    for i in range(1, NUM_PRODUCTS + 1):
        category = random.choice(categories)
        if category == 'Software':
            price = round(random.uniform(100, 5000), 2)
            cost = price * 0.1  # High margin
        elif category == 'Hardware':
            price = round(random.uniform(500, 10000), 2)
            cost = price * 0.6  # Lower margin
        elif category == 'Services':
            price = round(random.uniform(50, 500), 2) # Hourly rate
            cost = price * 0.4
        else: # Consulting
            price = round(random.uniform(200, 1000), 2) # Hourly rate
            cost = price * 0.3
            
        products.append({
            'ProductID': i,
            'ProductName': f'{fake.word().capitalize()} {category} {fake.random_digit()}',
            'Category': category,
            'Price': price,
            'Cost': round(cost, 2)
        })
    
    df = pd.DataFrame(products)
    df.to_csv(f'{DATA_DIR}/products.csv', index=False)
    return df

def generate_customers(regions_df):
    print("Generating Customers...")
    segments = ['SMB', 'Mid-Market', 'Enterprise']
    customers = []
    region_ids = regions_df['RegionID'].tolist()
    
    for i in range(1, NUM_CUSTOMERS + 1):
        customers.append({
            'CustomerID': i,
            'CustomerName': fake.company(),
            'Segment': random.choice(segments),
            'RegionID': random.choice(region_ids),
            'SignupDate': fake.date_between(start_date='-5y', end_date='today')
        })
        
    df = pd.DataFrame(customers)
    df.to_csv(f'{DATA_DIR}/customers.csv', index=False)
    return df

def generate_sales(customers_df, products_df):
    print("Generating Sales Transactions...")
    transactions = []
    customer_ids = customers_df['CustomerID'].tolist()
    product_dict = products_df.set_index('ProductID').to_dict('index')
    product_ids = list(product_dict.keys())
    
    date_range = (END_DATE - START_DATE).days
    
    for i in range(1, NUM_TRANSACTIONS + 1):
        date = START_DATE + timedelta(days=random.randint(0, date_range))
        product_id = random.choice(product_ids)
        product = product_dict[product_id]
        quantity = random.randint(1, 20)
        revenue = round(product['Price'] * quantity, 2)
        cost = round(product['Cost'] * quantity, 2)
        margin = round(revenue - cost, 2)
        
        transactions.append({
            'OrderID': i,
            'OrderDate': date.strftime('%Y-%m-%d'),
            'CustomerID': random.choice(customer_ids),
            'ProductID': product_id,
            'Quantity': quantity,
            'Revenue': revenue,
            'Cost': cost,
            'Margin': margin
        })
        
    df = pd.DataFrame(transactions)
    df.to_csv(f'{DATA_DIR}/sales_transactions.csv', index=False)
    return df

def generate_targets(regions_df):
    print("Generating Monthly Targets...")
    targets = []
    region_ids = regions_df['RegionID'].tolist()
    months = pd.date_range(start=START_DATE, end=END_DATE, freq='ME') # Month End
    
    for region_id in region_ids:
        base_target = 500000 # Base target
        for month in months:
            # Add some seasonality/growth
            month_factor = 1 + (month.month - 6)**2 / 100 # Simple curve
            monthly_target = base_target * month_factor * random.uniform(0.9, 1.1)
            
            targets.append({
                'Month': month.strftime('%Y-%m-01'), # First day of month
                'RegionID': region_id,
                'RevenueTarget': round(monthly_target, 2)
            })
            
    df = pd.DataFrame(targets)
    df.to_csv(f'{DATA_DIR}/targets.csv', index=False)
    return df

if __name__ == "__main__":
    regions = generate_regions()
    products = generate_products()
    customers = generate_customers(regions)
    sales = generate_sales(customers, products)
    targets = generate_targets(regions)
    
    print("\nData Generation Complete!")
    print(f"Regions: {len(regions)}")
    print(f"Products: {len(products)}")
    print(f"Customers: {len(customers)}")
    print(f"Transactions: {len(sales)}")
    print(f"Targets: {len(targets)}")
