import pandas as pd
import sqlite3
import mysql.connector
import os
from pathlib import Path

def create_sqlite_from_mysql_dump(sql_file_path, sqlite_db_path):
    """
    Convert MySQL dump to SQLite database for easier pandas integration
    
    Args:
        sql_file_path (str): Path to the MySQL dump file
        sqlite_db_path (str): Path for the new SQLite database
    """
    print(f"Converting {sql_file_path} to SQLite database...")
    
    # Read the SQL file
    with open(sql_file_path, 'r', encoding='utf-8') as file:
        sql_content = file.read()
    
    # Create SQLite connection
    conn = sqlite3.connect(sqlite_db_path)
    cursor = conn.cursor()
    
    # Basic MySQL to SQLite conversion
    # Remove MySQL-specific syntax
    sql_content = sql_content.replace('ENGINE=InnoDB DEFAULT CHARSET=latin1;', ';')
    sql_content = sql_content.replace('AUTO_INCREMENT', '')
    sql_content = sql_content.replace('DEFAULT CURRENT_TIMESTAMP', 'DEFAULT (datetime("now"))')
    
    # Split into individual statements
    statements = sql_content.split(';')
    
    successful_statements = 0
    failed_statements = 0
    
    for statement in statements:
        statement = statement.strip()
        if statement and not statement.startswith('--') and not statement.startswith('/*'):
            try:
                cursor.execute(statement)
                successful_statements += 1
            except sqlite3.Error as e:
                failed_statements += 1
                # Continue with other statements
                pass
    
    conn.commit()
    conn.close()
    
    print(f"SQLite database created successfully!")
    print(f"Successful statements: {successful_statements}")
    print(f"Failed statements: {failed_statements}")
    
    return sqlite_db_path

def export_tables_to_csv(db_path, output_dir='csv_data', db_type='sqlite', mysql_config=None):
    """
    Export all tables from database to CSV files
    
    Args:
        db_path (str): Path to database file (for SQLite) or database name (for MySQL)
        output_dir (str): Directory to save CSV files
        db_type (str): 'sqlite' or 'mysql'
        mysql_config (dict): MySQL connection configuration
    """
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    # Connect to database
    if db_type == 'sqlite':
        conn = sqlite3.connect(db_path)
        print(f"Connected to SQLite database: {db_path}")
    elif db_type == 'mysql':
        conn = mysql.connector.connect(**mysql_config)
        print(f"Connected to MySQL database: {db_path}")
    else:
        raise ValueError("db_type must be 'sqlite' or 'mysql'")
    
    # Define table mappings (MySQL table name -> CSV friendly name)
    table_mappings = {
        'tbl_jual': 'sales',
        'tbl_detail_jual': 'sales_detail', 
        'tbl_barang': 'products',
        'tbl_kategori': 'categories',
        'tbl_beli': 'purchases',
        'tbl_detail_beli': 'purchase_details',
        'tbl_suplier': 'suppliers',
        'tbl_user': 'users',
        'tbl_retur': 'returns'
    }
    
    exported_files = []
    
    for table_name, csv_name in table_mappings.items():
        try:
            # Read table data
            df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            
            # Export to CSV
            csv_path = os.path.join(output_dir, f"{csv_name}.csv")
            df.to_csv(csv_path, index=False, encoding='utf-8')
            
            print(f"✓ Exported {table_name} -> {csv_path} ({len(df)} rows)")
            exported_files.append(csv_path)
            
        except Exception as e:
            print(f"✗ Failed to export {table_name}: {e}")
    
    conn.close()
    
    print(f"\nExport completed! {len(exported_files)} files saved to '{output_dir}' directory")
    return exported_files

def create_data_overview(csv_dir='csv_data'):
    """
    Create a data overview report from CSV files
    
    Args:
        csv_dir (str): Directory containing CSV files
    """
    print("\n" + "="*50)
    print("DATA OVERVIEW REPORT")
    print("="*50)
    
    csv_files = list(Path(csv_dir).glob('*.csv'))
    
    for csv_file in csv_files:
        try:
            df = pd.read_csv(csv_file)
            
            print(f"\n📊 {csv_file.name}")
            print(f"   Rows: {len(df):,}")
            print(f"   Columns: {len(df.columns)}")
            print(f"   Size: {csv_file.stat().st_size / 1024:.1f} KB")
            
            # Show column names
            print(f"   Columns: {', '.join(df.columns[:5])}{'...' if len(df.columns) > 5 else ''}")
            
            # Show data types
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                print(f"   Numeric columns: {len(numeric_cols)}")
            
            # Check for date columns
            date_cols = [col for col in df.columns if 'date' in col.lower() or 'tanggal' in col.lower()]
            if date_cols:
                print(f"   Date columns: {', '.join(date_cols)}")
                
        except Exception as e:
            print(f"✗ Error reading {csv_file.name}: {e}")

def main():
    """Main function to demonstrate the conversion process"""
    
    print("POS Database to CSV Converter")
    print("="*40)
    
    # Check if SQL file exists
    sql_file = "pos/db_penjualan.sql"
    if os.path.exists(sql_file):
        print(f"Found SQL file: {sql_file}")
        
        # Convert to SQLite
        sqlite_db = "pos_database.db"
        create_sqlite_from_mysql_dump(sql_file, sqlite_db)
        
        # Export to CSV
        print("\nExporting tables to CSV...")
        exported_files = export_tables_to_csv(sqlite_db, db_type='sqlite')
        
        # Create overview
        create_data_overview()
        
        print("\n" + "="*50)
        print("NEXT STEPS:")
        print("="*50)
        print("1. Use the generated CSV files with the POS Data Analyzer")
        print("2. Run: python pos_data_analysis.py")
        print("3. Or load individual CSV files with pandas:")
        print("\n   import pandas as pd")
        print("   sales_df = pd.read_csv('csv_data/sales.csv')")
        print("   products_df = pd.read_csv('csv_data/products.csv')")
        
    else:
        print(f"SQL file not found: {sql_file}")
        print("Please ensure the pos/db_penjualan.sql file exists")
        
        # Show alternative options
        print("\nAlternative options:")
        print("1. Connect directly to MySQL database")
        print("2. Manually export tables to CSV from your database tool")
        print("3. Use the demo mode in pos_data_analysis.py")

if __name__ == "__main__":
    main()