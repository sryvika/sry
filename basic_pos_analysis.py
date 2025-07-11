#!/usr/bin/env python3
"""
Basic POS Data Analysis using only built-in Python libraries
This script provides basic analysis of the extracted CSV data
"""

import csv
import os
from datetime import datetime
from collections import defaultdict, Counter

def read_csv_data(filename):
    """Read CSV file and return headers and data"""
    if not os.path.exists(filename):
        print(f"File {filename} not found!")
        return None, None
    
    with open(filename, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        headers = next(reader)
        data = list(reader)
    
    return headers, data

def analyze_sales_data():
    """Analyze sales data"""
    print("="*50)
    print("SALES DATA ANALYSIS")
    print("="*50)
    
    # Read sales data
    headers, sales_data = read_csv_data('csv_data/sales.csv')
    if not sales_data:
        return
    
    print(f"Total Sales Transactions: {len(sales_data)}")
    
    # Calculate total revenue
    total_revenue = 0
    transaction_values = []
    sales_by_type = defaultdict(list)
    
    for row in sales_data:
        try:
            # jual_total is at index 2, jual_keterangan is at index 6
            total_amount = float(row[2])
            sale_type = row[6] if len(row) > 6 else 'unknown'
            
            total_revenue += total_amount
            transaction_values.append(total_amount)
            sales_by_type[sale_type].append(total_amount)
            
        except (ValueError, IndexError):
            continue
    
    print(f"Total Revenue: Rp {total_revenue:,.2f}")
    print(f"Average Transaction: Rp {total_revenue/len(transaction_values):,.2f}")
    print(f"Minimum Transaction: Rp {min(transaction_values):,.2f}")
    print(f"Maximum Transaction: Rp {max(transaction_values):,.2f}")
    
    print(f"\nSales by Type:")
    for sale_type, amounts in sales_by_type.items():
        count = len(amounts)
        total = sum(amounts)
        avg = total / count if count > 0 else 0
        print(f"  {sale_type}: {count} transactions, Rp {total:,.2f} total, Rp {avg:,.2f} avg")

def analyze_products_data():
    """Analyze products data"""
    print("\n" + "="*50)
    print("PRODUCTS DATA ANALYSIS")
    print("="*50)
    
    # Read products data
    headers, products_data = read_csv_data('csv_data/products.csv')
    if not products_data:
        return
    
    print(f"Total Products: {len(products_data)}")
    
    # Analyze inventory
    low_stock_items = []
    total_stock_value = 0
    category_counts = Counter()
    
    for row in products_data:
        try:
            # barang_stok is at index 6, barang_min_stok is at index 7
            # barang_harpok is at index 3, barang_kategori_id is at index 10
            stock = int(row[6]) if row[6] else 0
            min_stock = int(row[7]) if row[7] else 0
            cost_price = float(row[3]) if row[3] else 0
            category_id = row[10] if len(row) > 10 else 'unknown'
            product_name = row[1]
            
            # Check for low stock
            if stock <= min_stock:
                low_stock_items.append({
                    'name': product_name,
                    'stock': stock,
                    'min_stock': min_stock
                })
            
            # Calculate stock value
            total_stock_value += stock * cost_price
            
            # Count by category
            category_counts[category_id] += 1
            
        except (ValueError, IndexError):
            continue
    
    print(f"Total Stock Value: Rp {total_stock_value:,.2f}")
    print(f"Low Stock Items: {len(low_stock_items)}")
    
    if low_stock_items:
        print("\nLow Stock Products (first 10):")
        for item in low_stock_items[:10]:
            print(f"  {item['name']}: {item['stock']} (min: {item['min_stock']})")
    
    print(f"\nTop 5 Categories by Product Count:")
    for category_id, count in category_counts.most_common(5):
        print(f"  Category {category_id}: {count} products")

def analyze_sales_detail():
    """Analyze sales detail data"""
    print("\n" + "="*50)
    print("SALES DETAIL ANALYSIS")
    print("="*50)
    
    # Read sales detail data
    headers, sales_detail_data = read_csv_data('csv_data/sales_detail.csv')
    if not sales_detail_data:
        return
    
    print(f"Total Sales Detail Records: {len(sales_detail_data)}")
    
    # Analyze top products
    product_sales = defaultdict(lambda: {'quantity': 0, 'revenue': 0, 'name': ''})
    
    for row in sales_detail_data:
        try:
            # d_jual_barang_id is at index 2, d_jual_barang_nama is at index 3
            # d_jual_qty is at index 6, d_jual_total is at index 9
            product_id = row[2]
            product_name = row[3]
            quantity = int(row[6]) if row[6] else 0
            total = float(row[9]) if row[9] else 0
            
            product_sales[product_id]['quantity'] += quantity
            product_sales[product_id]['revenue'] += total
            product_sales[product_id]['name'] = product_name
            
        except (ValueError, IndexError):
            continue
    
    # Sort by quantity
    top_by_quantity = sorted(product_sales.items(), 
                           key=lambda x: x[1]['quantity'], 
                           reverse=True)[:10]
    
    print("\nTop 10 Products by Quantity Sold:")
    for product_id, data in top_by_quantity:
        print(f"  {data['name'][:30]}: {data['quantity']} units, Rp {data['revenue']:,.2f}")
    
    # Sort by revenue
    top_by_revenue = sorted(product_sales.items(), 
                          key=lambda x: x[1]['revenue'], 
                          reverse=True)[:10]
    
    print("\nTop 10 Products by Revenue:")
    for product_id, data in top_by_revenue:
        print(f"  {data['name'][:30]}: Rp {data['revenue']:,.2f}, {data['quantity']} units")

def analyze_categories():
    """Analyze categories data"""
    print("\n" + "="*50)
    print("CATEGORIES ANALYSIS")
    print("="*50)
    
    # Read categories data
    headers, categories_data = read_csv_data('csv_data/categories.csv')
    if not categories_data:
        return
    
    print(f"Total Categories: {len(categories_data)}")
    
    print("\nAll Categories:")
    for row in categories_data:
        if len(row) >= 2:
            print(f"  {row[0]}: {row[1]}")

def generate_summary_report():
    """Generate a comprehensive summary report"""
    print("\n" + "="*60)
    print("POS BUSINESS SUMMARY REPORT")
    print("="*60)
    print(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Quick stats
    _, sales_data = read_csv_data('csv_data/sales.csv')
    _, products_data = read_csv_data('csv_data/products.csv')
    _, categories_data = read_csv_data('csv_data/categories.csv')
    
    if sales_data:
        total_transactions = len(sales_data)
        total_revenue = sum(float(row[2]) for row in sales_data if row[2])
        print(f"\n📊 Business Overview:")
        print(f"   Total Transactions: {total_transactions:,}")
        print(f"   Total Revenue: Rp {total_revenue:,.2f}")
        print(f"   Average Transaction: Rp {total_revenue/total_transactions:,.2f}")
    
    if products_data:
        print(f"   Total Products: {len(products_data):,}")
        print(f"   Total Categories: {len(categories_data):,}")
    
    print(f"\n📁 Available Data Files:")
    csv_files = ['sales.csv', 'sales_detail.csv', 'products.csv', 'categories.csv', 
                'purchases.csv', 'purchase_details.csv', 'suppliers.csv', 'users.csv']
    
    for csv_file in csv_files:
        file_path = f'csv_data/{csv_file}'
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"   ✓ {csv_file} ({file_size:,} bytes)")

def main():
    """Main function to run all analyses"""
    print("Basic POS Data Analysis Tool")
    print("="*40)
    print("Using built-in Python libraries only")
    
    # Check if csv_data directory exists
    if not os.path.exists('csv_data'):
        print("CSV data directory not found!")
        print("Please run: python3 simple_sql_extractor.py first")
        return
    
    # Run analyses
    analyze_sales_data()
    analyze_products_data()
    analyze_sales_detail()
    analyze_categories()
    generate_summary_report()
    
    print(f"\n{'='*60}")
    print("UPGRADE TO PANDAS FOR MORE FEATURES:")
    print("="*60)
    print("1. Install pandas: pip install pandas matplotlib seaborn")
    print("2. Run: python pos_data_analysis.py")
    print("3. Get visualizations, advanced analytics, and more!")

if __name__ == "__main__":
    main()