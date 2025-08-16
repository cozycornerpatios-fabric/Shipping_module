#!/usr/bin/env python3
"""
Simple Excel Rate Import Tool
Uses basic libraries to import FedEx and UPS rates from Excel
"""

import csv
import os
import zipfile
import xml.etree.ElementTree as ET
from config.database import DatabaseConfig

def read_excel_sheet_simple(excel_file_path: str, sheet_index: int):
    """Read Excel sheet using basic libraries"""
    print(f"📁 Reading Excel file: {excel_file_path}")
    
    if not os.path.exists(excel_file_path):
        print(f"❌ File not found: {excel_file_path}")
        return None
    
    try:
        # Excel files are ZIP files containing XML
        with zipfile.ZipFile(excel_file_path, 'r') as zip_file:
            # Get sheet names
            sheet_names = []
            with zip_file.open('xl/workbook.xml') as workbook:
                tree = ET.parse(workbook)
                root = tree.getroot()
                for sheet in root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet'):
                    sheet_names.append(sheet.get('name'))
            
            print(f"📄 Sheets found: {sheet_names}")
            
            if sheet_index >= len(sheet_names):
                print(f"❌ Sheet index {sheet_index} not found. Available: 0-{len(sheet_names)-1}")
                return None
            
            sheet_name = sheet_names[sheet_index]
            print(f"📊 Reading sheet: {sheet_name}")
            
            # Read the sheet data
            sheet_file = f'xl/worksheets/sheet{sheet_index + 1}.xml'
            with zip_file.open(sheet_file) as sheet:
                tree = ET.parse(sheet)
                root = tree.getroot()
                
                # Get shared strings
                shared_strings = []
                try:
                    with zip_file.open('xl/sharedStrings.xml') as strings_file:
                        strings_tree = ET.parse(strings_file)
                        strings_root = strings_tree.getroot()
                        for si in strings_root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si'):
                            text_elem = si.find('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')
                            if text_elem is not None:
                                shared_strings.append(text_elem.text or '')
                except:
                    pass
                
                # Extract data from sheet
                data = []
                max_col = 0
                
                for row in root.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
                    row_data = []
                    for cell in row.findall('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
                        col = cell.get('r', '')
                        if col:
                            col_num = 0
                            for char in col:
                                if char.isalpha():
                                    col_num = col_num * 26 + (ord(char.upper()) - ord('A') + 1)
                                else:
                                    break
                            col_num -= 1
                            
                            # Get cell value
                            value_elem = cell.find('.//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v')
                            if value_elem is not None:
                                value = value_elem.text or ''
                                
                                # Handle shared strings
                                if cell.get('t') == 's' and value.isdigit():
                                    string_index = int(value)
                                    if string_index < len(shared_strings):
                                        value = shared_strings[string_index]
                                
                                row_data.append((col_num, value))
                                max_col = max(max_col, col_num)
                    
                    if row_data:
                        # Sort by column and extract values
                        row_data.sort(key=lambda x: x[0])
                        values = [item[1] for item in row_data]
                        data.append(values)
                
                return data
                
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return None

def import_fedex_rates_from_excel(excel_file_path: str):
    """Import FedEx rate lookup table from Excel file (3rd sheet)"""
    print(f"📦 Importing FedEx rate lookup table from Excel...")
    
    data = read_excel_sheet_simple(excel_file_path, 2)  # 3rd sheet (index 2)
    if not data:
        return False
    
    print(f"📊 Found {len(data)} rows")
    if len(data) > 0:
        print(f"📋 Sample data: {data[0]}")
    
    supabase = DatabaseConfig.get_supabase_client()
    
    # Clear existing FedEx rates
    print("🗑️  Clearing existing FedEx rates...")
    supabase.table('fedex_rate').delete().neq('weight', 0).execute()
    
    imported_count = 0
    skipped_count = 0
    
    for i, row in enumerate(data):
        if i < 10:  # Skip first 10 rows (headings and empty rows)
            continue
            
        try:
            if len(row) < 5:
                skipped_count += 1
                continue
            
            # Read weight from Excel (Column A) - this is the lookup weight
            try:
                lookup_weight_kg = float(row[0])  # Weight column for lookup
                if lookup_weight_kg <= 0:
                    skipped_count += 1
                    continue
            except:
                skipped_count += 1
                continue
            
            # Parse rate components
            try:
                freight = float(row[1]) if len(row) > 1 else 0  # Freight column
                fsc = float(row[2]) if len(row) > 2 else 0      # FSC column
                gst = float(row[3]) if len(row) > 3 else 0      # GST column
                total = float(row[4]) if len(row) > 4 else 0    # Total column
            except:
                freight = fsc = gst = total = 0
            
            # If total is 0, calculate it
            if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
                total = freight + fsc + gst
            
            # Insert into database
            rate_data = {
                'weight': lookup_weight_kg,
                'freight': freight,
                'fsc': fsc,
                'gst': gst,
                'total': total
            }
            
            supabase.table('fedex_rate').insert(rate_data).execute()
            imported_count += 1
            
            if imported_count % 10 == 0:
                print(f"   ✅ Imported {imported_count} FedEx rates...")
                
        except Exception as e:
            print(f"   ⚠️  Skipping row {i + 1} due to error: {e}")
            skipped_count += 1
            continue
    
    print(f"✅ Successfully imported {imported_count} FedEx rates")
    if skipped_count > 0:
        print(f"⚠️  Skipped {skipped_count} rows")
    return True

def import_ups_rates_from_excel(excel_file_path: str):
    """Import UPS rate lookup table from Excel file (2nd sheet)"""
    print(f"📦 Importing UPS rate lookup table from Excel...")
    
    data = read_excel_sheet_simple(excel_file_path, 1)  # 2nd sheet (index 1)
    if not data:
        return False
    
    print(f"📊 Found {len(data)} rows")
    if len(data) > 0:
        print(f"📋 Sample data: {data[0]}")
    
    supabase = DatabaseConfig.get_supabase_client()
    
    # Clear existing UPS rates
    print("🗑️  Clearing existing UPS rates...")
    supabase.table('ups_rate').delete().neq('weight', 0).execute()
    
    imported_count = 0
    skipped_count = 0
    
    for i, row in enumerate(data):
        if i < 3:  # Skip first 3 rows (headings), data starts from row 4 (index 3)
            continue
            
        # now expect exactly 10 columns: A–E + G–K
        if len(row) < 10:
            skipped_count += 1
            continue
        
        try:
            # Read zone from Excel (now at index 5)
            zone = float(row[5])
            if zone <= 0:
                skipped_count += 1
                continue
        except (ValueError, TypeError):
            print(f"   ⚠️  Row {i+1}: Cannot convert '{row[5]}' to float")
            skipped_count += 1
            continue
        
        # Parse rate components (H–K now at 6–9)
        try:
            freight = float(row[6])
            fsc     = float(row[7])
            gst     = float(row[8])
            total   = float(row[9])
        except Exception:
            freight = fsc = gst = total = 0
        
        # If total is 0, calculate it
        if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
            total = freight + fsc + gst
        
        # Insert into database
        rate_data = {
            'weight': zone,  
            'freight': freight,
            'fsc': fsc,
            'gst': gst,
            'total': total
        }
        
        supabase.table('ups_rate').insert(rate_data).execute()
        imported_count += 1
        
        if imported_count % 10 == 0:
            print(f"   ✅ Imported {imported_count} UPS rates...")
            
    print(f"✅ Successfully imported {imported_count} UPS rates")
    if skipped_count > 0:
        print(f"⚠️  Skipped {skipped_count} rows")
    return True


def main():
    """Main function"""
    print("🚀 Simple Excel Rate Import Tool")
    print("=" * 40)
    
    # Check if tables exist
    supabase = DatabaseConfig.get_supabase_client()
    
    try:
        # Test if tables exist
        fedex_test = supabase.table('fedex_rate').select('weight').limit(1).execute()
        ups_test = supabase.table('ups_rate').select('weight').limit(1).execute()
        print("✅ Database tables found")
    except Exception as e:
        print("❌ Database tables not found. Please create them first:")
        print("   Run: python run_migrations.py")
        return
    
    # Default Excel file
    excel_file = "Shipment Compare Sheet.xlsx"
    
    if not os.path.exists(excel_file):
        excel_file = input("Enter Excel file path: ").strip()
        if not excel_file:
            print("❌ No file specified")
            return
    
    print(f"\n📁 Excel Import Options:")
    print("1. Import FedEx rates from Excel (3rd sheet)")
    print("2. Import UPS rates from Excel (2nd sheet)")
    print("3. Import both (FedEx + UPS)")
    print("4. Exit")
    
    while True:
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1':
            import_fedex_rates_from_excel(excel_file)
            
        elif choice == '2':
            import_ups_rates_from_excel(excel_file)
            
        elif choice == '3':
            print("\n🔄 Importing both FedEx and UPS rates...")
            import_fedex_rates_from_excel(excel_file)
            print()
            import_ups_rates_from_excel(excel_file)
            
        elif choice == '4':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid option. Please select 1-4.")

if __name__ == "__main__":
    main() 