#!/usr/bin/env python3
"""
Simple SQL to CSV extractor using only built-in Python libraries
This script extracts data from the POS SQL file and converts it to CSV format
"""

import re
import csv
import os
from pathlib import Path

def extract_insert_statements(sql_content):
    """Extract INSERT statements from SQL content"""
    # Find all INSERT statements
    insert_pattern = r"INSERT INTO `(\w+)`.*?VALUES\s*(.+?);"
    matches = re.findall(insert_pattern, sql_content, re.DOTALL | re.IGNORECASE)
    
    extracted_data = {}
    
    for table_name, values_part in matches:
        if table_name not in extracted_data:
            extracted_data[table_name] = []
        
        # Extract individual value tuples
        # This is a simplified parser - might not handle all edge cases
        values_pattern = r"\(([^)]+)\)"
        value_matches = re.findall(values_pattern, values_part)
        
        for value_match in value_matches:
            # Split by comma, but be careful with quotes
            values = []
            current_value = ""
            in_quotes = False
            quote_char = None
            
            i = 0
            while i < len(value_match):
                char = value_match[i]
                
                if char in ["'", '"'] and (i == 0 or value_match[i-1] != '\\'):
                    if not in_quotes:
                        in_quotes = True
                        quote_char = char
                    elif char == quote_char:
                        in_quotes = False
                        quote_char = None
                elif char == ',' and not in_quotes:
                    values.append(current_value.strip().strip("'\""))
                    current_value = ""
                    i += 1
                    continue
                
                current_value += char
                i += 1
            
            # Add the last value
            if current_value:
                values.append(current_value.strip().strip("'\""))
            
            extracted_data[table_name].append(values)
    
    return extracted_data

def get_table_columns(sql_content, table_name):
    """Extract column names from CREATE TABLE statement"""
    # Find CREATE TABLE statement for the specific table
    create_pattern = rf"CREATE TABLE `{table_name}`\s*\((.+?)\)\s*ENGINE"
    match = re.search(create_pattern, sql_content, re.DOTALL | re.IGNORECASE)
    
    if not match:
        return None
    
    columns_part = match.group(1)
    
    # Extract column definitions
    column_pattern = r"`(\w+)`\s+\w+"
    columns = re.findall(column_pattern, columns_part)
    
    return columns

def convert_to_csv(sql_file_path, output_dir='csv_data'):
    """Convert SQL file to CSV files"""
    
    print(f"Reading SQL file: {sql_file_path}")
    
    # Read SQL file
    try:
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()
    except Exception as e:
        print(f"Error reading SQL file: {e}")
        return
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    # Extract data
    print("Extracting data from SQL file...")
    extracted_data = extract_insert_statements(sql_content)
    
    # Table name mappings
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
    
    for table_name, data_rows in extracted_data.items():
        if table_name in table_mappings:
            csv_name = table_mappings[table_name]
            
            # Get column names
            columns = get_table_columns(sql_content, table_name)
            
            if columns and data_rows:
                csv_file_path = os.path.join(output_dir, f"{csv_name}.csv")
                
                try:
                    with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
                        writer = csv.writer(csvfile)
                        
                        # Write header
                        writer.writerow(columns)
                        
                        # Write data rows
                        for row in data_rows:
                            # Pad row if necessary
                            while len(row) < len(columns):
                                row.append('')
                            # Truncate row if too long
                            row = row[:len(columns)]
                            writer.writerow(row)
                    
                    print(f"✓ Exported {table_name} -> {csv_file_path} ({len(data_rows)} rows)")
                    exported_files.append(csv_file_path)
                    
                except Exception as e:
                    print(f"✗ Error writing {csv_file_path}: {e}")
            else:
                print(f"✗ Could not extract data for {table_name}")
    
    return exported_files

def create_simple_overview(csv_dir='csv_data'):
    """Create a simple overview of the CSV files"""
    print(f"\n{'='*50}")
    print("CSV FILES OVERVIEW")
    print(f"{'='*50}")
    
    csv_files = list(Path(csv_dir).glob('*.csv'))
    
    for csv_file in csv_files:
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)
                row_count = sum(1 for _ in reader)
            
            print(f"\n📊 {csv_file.name}")
            print(f"   Rows: {row_count:,}")
            print(f"   Columns: {len(headers)}")
            print(f"   Size: {csv_file.stat().st_size / 1024:.1f} KB")
            print(f"   Headers: {', '.join(headers[:5])}{'...' if len(headers) > 5 else ''}")
            
        except Exception as e:
            print(f"✗ Error reading {csv_file.name}: {e}")

def main():
    """Main function"""
    print("Simple POS SQL to CSV Converter")
    print("="*40)
    
    sql_file = "pos/db_penjualan.sql"
    
    if os.path.exists(sql_file):
        print(f"Found SQL file: {sql_file}")
        
        # Convert to CSV
        exported_files = convert_to_csv(sql_file)
        
        if exported_files:
            print(f"\n✓ Successfully exported {len(exported_files)} files!")
            
            # Create overview
            create_simple_overview()
            
            print(f"\n{'='*50}")
            print("NEXT STEPS:")
            print(f"{'='*50}")
            print("1. Install required packages:")
            print("   pip install pandas matplotlib seaborn")
            print("")
            print("2. Use the CSV files with pandas:")
            print("   import pandas as pd")
            print("   sales_df = pd.read_csv('csv_data/sales.csv')")
            print("   print(sales_df.head())")
            print("")
            print("3. Run the full analysis:")
            print("   python pos_data_analysis.py")
            
        else:
            print("No files were exported successfully.")
    else:
        print(f"SQL file not found: {sql_file}")

if __name__ == "__main__":
    main()