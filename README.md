# POS Data Analysis with Pandas

This project provides comprehensive tools for analyzing Point of Sale (POS) data from the `db_penjualan` database using Python and pandas.

## Overview

The project includes tools to:
- Extract data from SQL database files
- Convert SQL data to CSV format for easy analysis
- Perform comprehensive business intelligence analysis
- Generate visualizations and reports
- Analyze sales trends, inventory, and product performance

## Quick Start

### Option 1: Basic Analysis (No Dependencies Required)

1. **Extract data from SQL:**
   ```bash
   python3 simple_sql_extractor.py
   ```

2. **Run basic analysis:**
   ```bash
   python3 basic_pos_analysis.py
   ```

### Option 2: Full Analysis with Pandas

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Extract data (if not done already):**
   ```bash
   python3 simple_sql_extractor.py
   ```

3. **Run comprehensive analysis:**
   ```bash
   python3 pos_data_analysis.py
   ```

## Files Description

### Core Scripts

- **`pos_data_analysis.py`** - Comprehensive POS analysis using pandas
  - Sales trend analysis
  - Product performance analysis
  - Inventory management insights
  - Data visualizations
  - Profit analysis

- **`simple_sql_extractor.py`** - Converts SQL database to CSV files
  - Uses only built-in Python libraries
  - Extracts all tables from the database
  - Creates clean CSV files for analysis

- **`basic_pos_analysis.py`** - Basic analysis without pandas
  - Sales summary and trends
  - Inventory status
  - Top products analysis
  - Uses only built-in Python libraries

### Utility Files

- **`sql_to_csv_converter.py`** - Advanced SQL to CSV converter (requires pandas)
- **`requirements.txt`** - Python package dependencies
- **`README.md`** - This documentation file

### Data Files

After running the extractor, you'll find these CSV files in the `csv_data/` directory:

- **`sales.csv`** - Sales transactions (tbl_jual)
- **`sales_detail.csv`** - Detailed sales records (tbl_detail_jual)
- **`products.csv`** - Product catalog (tbl_barang)
- **`categories.csv`** - Product categories (tbl_kategori)
- **`purchases.csv`** - Purchase orders (tbl_beli)
- **`purchase_details.csv`** - Purchase details (tbl_detail_beli)
- **`suppliers.csv`** - Supplier information (tbl_suplier)
- **`users.csv`** - System users (tbl_user)

## Database Schema

The original database contains these tables:

| Table | Description | Records |
|-------|-------------|---------|
| `tbl_jual` | Sales transactions | 33 |
| `tbl_detail_jual` | Sales line items | 39 |
| `tbl_barang` | Products catalog | 218 |
| `tbl_kategori` | Product categories | 35 |
| `tbl_beli` | Purchase orders | 2 |
| `tbl_detail_beli` | Purchase details | 2 |
| `tbl_suplier` | Suppliers | 5 |
| `tbl_user` | System users | 5 |

## Sample Analysis Results

From the basic analysis, here are some key insights from your POS data:

### Sales Summary
- **Total Transactions:** 33
- **Total Revenue:** Rp 36,710,000
- **Average Transaction:** Rp 1,112,424
- **Sales Types:** 
  - Retail (eceran): 30 transactions, Rp 34,204,000
  - Wholesale (grosir): 3 transactions, Rp 2,506,000

### Top Products by Revenue
1. **Sansui SA5200i** - Rp 17,510,000 (Audio equipment)
2. **Kenwood Series 4 DDX418BT** - Rp 16,050,000 (Head unit)
3. **Pioneer AVH-A105DVD** - Rp 2,812,000 (Head unit)

### Inventory Status
- **Total Products:** 218 items
- **Stock Value:** Rp 1,401,285,545
- **Low Stock Items:** 18 products need restocking

### Product Categories
The business focuses on automotive electronics with 35 categories including:
- HEAD UNIT
- TV HEADREST  
- ACCESSORIES CAR
- POWER AUDIO
- And more...

## Advanced Analysis Features

When using the pandas version (`pos_data_analysis.py`), you get:

### Sales Analytics
- Monthly and yearly sales trends
- Seasonal analysis
- Customer behavior patterns
- Sales performance by user/salesperson

### Product Analytics
- Product profitability analysis
- Inventory turnover rates
- ABC analysis for inventory management
- Category performance comparison

### Visualizations
- Sales trend charts
- Product performance graphs
- Profit margin distributions
- Category breakdown pie charts
- Inventory status dashboards

### Business Intelligence
- Profit and loss analysis
- Inventory optimization recommendations
- Sales forecasting capabilities
- Performance benchmarking

## Usage Examples

### Basic Pandas Usage
```python
import pandas as pd

# Load sales data
sales_df = pd.read_csv('csv_data/sales.csv')
products_df = pd.read_csv('csv_data/products.csv')

# View data
print(sales_df.head())
print(f"Total revenue: Rp {sales_df['jual_total'].sum():,.2f}")

# Analyze by date
sales_df['jual_tanggal'] = pd.to_datetime(sales_df['jual_tanggal'])
monthly_sales = sales_df.groupby(sales_df['jual_tanggal'].dt.month)['jual_total'].sum()
print(monthly_sales)
```

### Using the POSDataAnalyzer Class
```python
from pos_data_analysis import POSDataAnalyzer

# Initialize analyzer
analyzer = POSDataAnalyzer()

# Load CSV data
csv_files = {
    'sales': 'csv_data/sales.csv',
    'sales_detail': 'csv_data/sales_detail.csv',
    'products': 'csv_data/products.csv',
    'categories': 'csv_data/categories.csv'
}
analyzer.load_data_from_csv(csv_files)

# Run analysis
analyzer.clean_data()
analyzer.generate_sales_summary()
analyzer.analyze_top_products()
analyzer.analyze_inventory_status()
analyzer.create_visualizations()
```

## Business Insights

Based on the analysis of your POS data:

### Strengths
- Strong focus on automotive electronics
- High-value transactions (avg Rp 1.1M)
- Diverse product portfolio (218 products)
- Good category spread (35 categories)

### Opportunities
- 18 products are low on stock - reorder needed
- Retail sales dominate (91% of transactions)
- High-value audio equipment performing well
- Inventory value is significant (Rp 1.4B)

### Recommendations
1. **Inventory Management:** Restock 18 low-stock items
2. **Sales Focus:** Push high-margin audio products
3. **Wholesale Growth:** Develop wholesale channel (only 9% currently)
4. **Category Analysis:** Focus on top-performing categories

## Troubleshooting

### Common Issues

1. **"No module named 'pandas'"**
   ```bash
   pip install pandas matplotlib seaborn
   ```

2. **"CSV data directory not found"**
   ```bash
   python3 simple_sql_extractor.py
   ```

3. **Permission errors**
   ```bash
   chmod +x *.py
   ```

4. **Encoding issues**
   - Ensure SQL file is UTF-8 encoded
   - Files should be in the `pos/` directory

## System Requirements

- Python 3.7 or higher
- For basic analysis: No additional packages required
- For full analysis: pandas, matplotlib, seaborn, numpy

## License

This project is open source and available for educational and commercial use.

## Support

For questions or issues:
1. Check the troubleshooting section
2. Ensure all files are in the correct directories
3. Verify Python version compatibility
4. Check that the SQL file exists in `pos/db_penjualan.sql`