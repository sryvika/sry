import pandas as pd
import sqlite3
import mysql.connector
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import warnings
warnings.filterwarnings('ignore')

class POSDataAnalyzer:
    """
    A comprehensive class for analyzing Point of Sale (POS) data
    from the db_penjualan database using pandas
    """
    
    def __init__(self, db_path=None, mysql_config=None):
        """
        Initialize the POS Data Analyzer
        
        Args:
            db_path (str): Path to SQLite database file
            mysql_config (dict): MySQL connection configuration
        """
        self.connection = None
        self.sales_df = None
        self.sales_detail_df = None
        self.products_df = None
        self.categories_df = None
        self.purchases_df = None
        self.suppliers_df = None
        
        if db_path:
            self.connect_sqlite(db_path)
        elif mysql_config:
            self.connect_mysql(mysql_config)
    
    def connect_mysql(self, config):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**config)
            print("Successfully connected to MySQL database!")
        except Exception as e:
            print(f"Error connecting to MySQL: {e}")
    
    def connect_sqlite(self, db_path):
        """Connect to SQLite database"""
        try:
            self.connection = sqlite3.connect(db_path)
            print("Successfully connected to SQLite database!")
        except Exception as e:
            print(f"Error connecting to SQLite: {e}")
    
    def load_data_from_csv(self, csv_files):
        """
        Load data from CSV files
        
        Args:
            csv_files (dict): Dictionary with table names as keys and CSV file paths as values
        """
        try:
            if 'sales' in csv_files:
                self.sales_df = pd.read_csv(csv_files['sales'])
                print("Sales data loaded successfully!")
            
            if 'sales_detail' in csv_files:
                self.sales_detail_df = pd.read_csv(csv_files['sales_detail'])
                print("Sales detail data loaded successfully!")
            
            if 'products' in csv_files:
                self.products_df = pd.read_csv(csv_files['products'])
                print("Products data loaded successfully!")
            
            if 'categories' in csv_files:
                self.categories_df = pd.read_csv(csv_files['categories'])
                print("Categories data loaded successfully!")
            
        except Exception as e:
            print(f"Error loading CSV files: {e}")
    
    def load_data_from_database(self):
        """Load data from database connection"""
        if not self.connection:
            print("No database connection available!")
            return
        
        try:
            # Load sales data
            self.sales_df = pd.read_sql_query("""
                SELECT 
                    jual_nofak as invoice_no,
                    jual_tanggal as sale_date,
                    jual_total as total_amount,
                    jual_jml_uang as amount_paid,
                    jual_kembalian as change_amount,
                    jual_user_id as user_id,
                    jual_keterangan as sale_type
                FROM tbl_jual
            """, self.connection)
            
            # Load sales detail data
            self.sales_detail_df = pd.read_sql_query("""
                SELECT 
                    d_jual_nofak as invoice_no,
                    d_jual_barang_id as product_id,
                    d_jual_barang_nama as product_name,
                    d_jual_barang_satuan as unit,
                    d_jual_barang_harpok as cost_price,
                    d_jual_barang_harjul as selling_price,
                    d_jual_qty as quantity,
                    d_jual_diskon as discount,
                    d_jual_total as total
                FROM tbl_detail_jual
            """, self.connection)
            
            # Load products data
            self.products_df = pd.read_sql_query("""
                SELECT 
                    barang_id as product_id,
                    barang_nama as product_name,
                    barang_satuan as unit,
                    barang_harpok as cost_price,
                    barang_harjul as selling_price,
                    barang_harjul_grosir as wholesale_price,
                    barang_stok as stock,
                    barang_min_stok as min_stock,
                    barang_kategori_id as category_id
                FROM tbl_barang
            """, self.connection)
            
            # Load categories data
            self.categories_df = pd.read_sql_query("""
                SELECT 
                    kategori_id as category_id,
                    kategori_nama as category_name
                FROM tbl_kategori
            """, self.connection)
            
            print("All data loaded successfully from database!")
            
        except Exception as e:
            print(f"Error loading data from database: {e}")
    
    def clean_data(self):
        """Clean and preprocess the loaded data"""
        if self.sales_df is not None:
            # Convert date columns
            self.sales_df['sale_date'] = pd.to_datetime(self.sales_df['sale_date'])
            
            # Extract date components
            self.sales_df['year'] = self.sales_df['sale_date'].dt.year
            self.sales_df['month'] = self.sales_df['sale_date'].dt.month
            self.sales_df['day'] = self.sales_df['sale_date'].dt.day
            self.sales_df['weekday'] = self.sales_df['sale_date'].dt.day_name()
            
        if self.sales_detail_df is not None and self.products_df is not None:
            # Merge sales detail with product information
            self.sales_detail_df = self.sales_detail_df.merge(
                self.products_df[['product_id', 'category_id']], 
                on='product_id', 
                how='left'
            )
            
            # Calculate profit
            self.sales_detail_df['profit'] = (
                self.sales_detail_df['selling_price'] - self.sales_detail_df['cost_price']
            ) * self.sales_detail_df['quantity']
            
            # Calculate profit margin
            self.sales_detail_df['profit_margin'] = (
                (self.sales_detail_df['selling_price'] - self.sales_detail_df['cost_price']) / 
                self.sales_detail_df['selling_price'] * 100
            )
        
        print("Data cleaning completed!")
    
    def generate_sales_summary(self):
        """Generate comprehensive sales summary"""
        if self.sales_df is None:
            print("Sales data not available!")
            return
        
        print("=== SALES SUMMARY ===")
        print(f"Total Sales Transactions: {len(self.sales_df):,}")
        print(f"Total Revenue: Rp {self.sales_df['total_amount'].sum():,.2f}")
        print(f"Average Transaction Value: Rp {self.sales_df['total_amount'].mean():,.2f}")
        print(f"Date Range: {self.sales_df['sale_date'].min()} to {self.sales_df['sale_date'].max()}")
        
        # Sales by type
        print("\n=== SALES BY TYPE ===")
        sales_by_type = self.sales_df.groupby('sale_type')['total_amount'].agg(['count', 'sum', 'mean'])
        sales_by_type.columns = ['Transactions', 'Total Revenue', 'Avg Transaction']
        print(sales_by_type)
        
        return sales_by_type
    
    def analyze_monthly_trends(self):
        """Analyze monthly sales trends"""
        if self.sales_df is None:
            print("Sales data not available!")
            return
        
        monthly_sales = self.sales_df.groupby(['year', 'month']).agg({
            'total_amount': ['sum', 'count', 'mean']
        }).round(2)
        
        monthly_sales.columns = ['Total Revenue', 'Transaction Count', 'Avg Transaction']
        monthly_sales = monthly_sales.reset_index()
        monthly_sales['period'] = monthly_sales['year'].astype(str) + '-' + monthly_sales['month'].astype(str).str.zfill(2)
        
        print("=== MONTHLY SALES TRENDS ===")
        print(monthly_sales[['period', 'Total Revenue', 'Transaction Count', 'Avg Transaction']])
        
        return monthly_sales
    
    def analyze_top_products(self, top_n=10):
        """Analyze top-selling products"""
        if self.sales_detail_df is None:
            print("Sales detail data not available!")
            return
        
        # Top products by quantity
        top_by_qty = self.sales_detail_df.groupby(['product_id', 'product_name']).agg({
            'quantity': 'sum',
            'total': 'sum',
            'profit': 'sum'
        }).sort_values('quantity', ascending=False).head(top_n)
        
        print(f"=== TOP {top_n} PRODUCTS BY QUANTITY ===")
        print(top_by_qty)
        
        # Top products by revenue
        top_by_revenue = self.sales_detail_df.groupby(['product_id', 'product_name']).agg({
            'quantity': 'sum',
            'total': 'sum',
            'profit': 'sum'
        }).sort_values('total', ascending=False).head(top_n)
        
        print(f"\n=== TOP {top_n} PRODUCTS BY REVENUE ===")
        print(top_by_revenue)
        
        return top_by_qty, top_by_revenue
    
    def analyze_categories(self):
        """Analyze sales by product categories"""
        if self.sales_detail_df is None or self.categories_df is None:
            print("Required data not available!")
            return
        
        # Merge with categories
        category_sales = self.sales_detail_df.merge(
            self.categories_df, on='category_id', how='left'
        )
        
        category_summary = category_sales.groupby('category_name').agg({
            'quantity': 'sum',
            'total': 'sum',
            'profit': 'sum'
        }).sort_values('total', ascending=False)
        
        print("=== SALES BY CATEGORY ===")
        print(category_summary)
        
        return category_summary
    
    def analyze_inventory_status(self):
        """Analyze current inventory status"""
        if self.products_df is None:
            print("Products data not available!")
            return
        
        print("=== INVENTORY STATUS ===")
        print(f"Total Products: {len(self.products_df)}")
        
        # Low stock items
        low_stock = self.products_df[self.products_df['stock'] <= self.products_df['min_stock']]
        print(f"Low Stock Items: {len(low_stock)}")
        
        if len(low_stock) > 0:
            print("\n=== LOW STOCK PRODUCTS ===")
            print(low_stock[['product_name', 'stock', 'min_stock']].head(10))
        
        # Stock value
        self.products_df['stock_value'] = self.products_df['stock'] * self.products_df['cost_price']
        total_stock_value = self.products_df['stock_value'].sum()
        print(f"\nTotal Stock Value: Rp {total_stock_value:,.2f}")
        
        return low_stock
    
    def create_visualizations(self):
        """Create data visualizations"""
        plt.style.use('seaborn-v0_8')
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        if self.sales_df is not None:
            # Monthly sales trend
            monthly_data = self.sales_df.groupby(['year', 'month'])['total_amount'].sum().reset_index()
            monthly_data['period'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
            
            axes[0, 0].plot(monthly_data['period'], monthly_data['total_amount'], marker='o')
            axes[0, 0].set_title('Monthly Sales Trend')
            axes[0, 0].set_xlabel('Month')
            axes[0, 0].set_ylabel('Total Sales (Rp)')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Sales by type
            sales_by_type = self.sales_df['sale_type'].value_counts()
            axes[0, 1].pie(sales_by_type.values, labels=sales_by_type.index, autopct='%1.1f%%')
            axes[0, 1].set_title('Sales Distribution by Type')
        
        if self.sales_detail_df is not None:
            # Top 10 products by quantity
            top_products = self.sales_detail_df.groupby('product_name')['quantity'].sum().nlargest(10)
            axes[1, 0].barh(range(len(top_products)), top_products.values)
            axes[1, 0].set_yticks(range(len(top_products)))
            axes[1, 0].set_yticklabels([name[:20] + '...' if len(name) > 20 else name for name in top_products.index])
            axes[1, 0].set_title('Top 10 Products by Quantity Sold')
            axes[1, 0].set_xlabel('Quantity')
            
            # Profit margin distribution
            axes[1, 1].hist(self.sales_detail_df['profit_margin'].dropna(), bins=30, alpha=0.7)
            axes[1, 1].set_title('Profit Margin Distribution')
            axes[1, 1].set_xlabel('Profit Margin (%)')
            axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        plt.savefig('pos_analysis_dashboard.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Visualizations saved as 'pos_analysis_dashboard.png'")
    
    def export_analysis_report(self, filename='pos_analysis_report.txt'):
        """Export comprehensive analysis report"""
        with open(filename, 'w') as f:
            f.write("POS DATA ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            if self.sales_df is not None:
                f.write("SALES SUMMARY\n")
                f.write("-" * 20 + "\n")
                f.write(f"Total Transactions: {len(self.sales_df):,}\n")
                f.write(f"Total Revenue: Rp {self.sales_df['total_amount'].sum():,.2f}\n")
                f.write(f"Average Transaction: Rp {self.sales_df['total_amount'].mean():,.2f}\n\n")
            
            if self.products_df is not None:
                low_stock = self.products_df[self.products_df['stock'] <= self.products_df['min_stock']]
                f.write("INVENTORY STATUS\n")
                f.write("-" * 20 + "\n")
                f.write(f"Total Products: {len(self.products_df)}\n")
                f.write(f"Low Stock Items: {len(low_stock)}\n\n")
        
        print(f"Analysis report exported to {filename}")

# Example usage and demo functions
def demo_with_sample_data():
    """Demo function with sample data creation"""
    print("Creating sample POS data for demonstration...")
    
    # Create sample sales data
    sample_sales = pd.DataFrame({
        'invoice_no': ['INV001', 'INV002', 'INV003'],
        'sale_date': pd.to_datetime(['2024-01-15', '2024-01-16', '2024-01-17']),
        'total_amount': [150000, 250000, 180000],
        'amount_paid': [150000, 300000, 200000],
        'change_amount': [0, 50000, 20000],
        'user_id': [1, 1, 2],
        'sale_type': ['eceran', 'eceran', 'grosir']
    })
    
    # Create sample products data
    sample_products = pd.DataFrame({
        'product_id': ['BR001', 'BR002', 'BR003'],
        'product_name': ['Kabel USB', 'Charger HP', 'Earphone'],
        'unit': ['PCS', 'PCS', 'PCS'],
        'cost_price': [15000, 25000, 35000],
        'selling_price': [20000, 35000, 50000],
        'wholesale_price': [18000, 30000, 45000],
        'stock': [50, 30, 20],
        'min_stock': [10, 5, 5],
        'category_id': [1, 1, 2]
    })
    
    # Initialize analyzer with sample data
    analyzer = POSDataAnalyzer()
    analyzer.sales_df = sample_sales
    analyzer.products_df = sample_products
    
    # Run analysis
    analyzer.clean_data()
    analyzer.generate_sales_summary()
    analyzer.analyze_inventory_status()
    
    return analyzer

# Main execution
if __name__ == "__main__":
    print("POS Data Analysis Tool")
    print("=" * 40)
    
    # Option 1: Connect to MySQL database
    # mysql_config = {
    #     'host': 'localhost',
    #     'user': 'your_username',
    #     'password': 'your_password',
    #     'database': 'db_penjualan'
    # }
    # analyzer = POSDataAnalyzer(mysql_config=mysql_config)
    
    # Option 2: Load from CSV files
    # csv_files = {
    #     'sales': 'tbl_jual.csv',
    #     'sales_detail': 'tbl_detail_jual.csv',
    #     'products': 'tbl_barang.csv',
    #     'categories': 'tbl_kategori.csv'
    # }
    # analyzer = POSDataAnalyzer()
    # analyzer.load_data_from_csv(csv_files)
    
    # Option 3: Run demo with sample data
    analyzer = demo_with_sample_data()
    
    print("\nAnalysis completed! Check the generated reports and visualizations.")