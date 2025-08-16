#!/usr/bin/env python3
"""
Import FedEx and UPS rates from Excel file
Usage: python import_excel_rates.py
"""

import pandas as pd
import os
from config.database import DatabaseConfig

def import_fedex_rates_from_excel(excel_file_path: str, sheet_name: str = None):
    """Import FedEx rates from Excel file"""
    print(f"📁 Importing FedEx rates from: {excel_file_path}")
    
    if not os.path.exists(excel_file_path):
        print(f"❌ File not found: {excel_file_path}")
        return False
    
    supabase = DatabaseConfig.get_supabase_client()
    
    try:
        # Read Excel file - try different sheet options
        if sheet_name:
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
        else:
            # Try to read the 2nd sheet (index 1)
            try:
                df = pd.read_excel(excel_file_path, sheet_name=1)
            except:
                # If that fails, try sheet name "FedEx" or "Sheet2"
                try:
                    df = pd.read_excel(excel_file_path, sheet_name="FedEx")
                except:
                    df = pd.read_excel(excel_file_path, sheet_name="Sheet2")
        
        print(f"📊 Found {len(df)} rows in FedEx sheet")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Clear existing FedEx rates
        print("🗑️  Clearing existing FedEx rates...")
        supabase.table('fedex_rate').delete().neq('weight', 0).execute()
        
        imported_count = 0
        skipped_count = 0
        
        for index, row in df.iterrows():
            try:
                # Try different column name variations for weight
                weight_col = None
                for col in ['weight', 'kgs', 'Weight', 'KGS', 'Weight (kg)', 'Weight(kg)']:
                    if col in df.columns:
                        weight_col = col
                        break
                
                if not weight_col:
                    print(f"❌ No weight column found. Available columns: {list(df.columns)}")
                    return False
                
                # Get weight and convert kg to lbs
                weight_kg = float(row[weight_col])
                if pd.isna(weight_kg) or weight_kg <= 0:
                    skipped_count += 1
                    continue
                    
                weight_lbs = round(weight_kg * 2.20462, 2)
                
                # Try different column name variations for rate components
                freight = 0
                fsc = 0
                gst = 0
                total = 0
                
                # Find freight column
                for col in ['freight', 'g', 'Freight', 'G', 'Freight Rate']:
                    if col in df.columns and not pd.isna(row[col]):
                        freight = float(row[col])
                        break
                
                # Find FSC column
                for col in ['fsc', 'fsc_pct', 'FSC', 'FSC_PCT', 'Fuel Surcharge']:
                    if col in df.columns and not pd.isna(row[col]):
                        fsc = float(row[col])
                        break
                
                # Find GST column
                for col in ['gst', 'gst_pct', 'GST', 'GST_PCT', 'Tax']:
                    if col in df.columns and not pd.isna(row[col]):
                        gst = float(row[col])
                        break
                
                # Find total column
                for col in ['total', 'Total', 'Total Rate', 'Total Cost']:
                    if col in df.columns and not pd.isna(row[col]):
                        total = float(row[col])
                        break
                
                # If total is 0, calculate it
                if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
                    total = freight + fsc + gst
                
                # Insert into database
                rate_data = {
                    'weight': weight_lbs,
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
                print(f"   ⚠️  Skipping row {index + 1} due to error: {e}")
                skipped_count += 1
                continue
        
        print(f"✅ Successfully imported {imported_count} FedEx rates")
        if skipped_count > 0:
            print(f"⚠️  Skipped {skipped_count} rows")
        return True
        
    except Exception as e:
        print(f"❌ Error importing FedEx rates: {e}")
        return False

def import_ups_rates_from_excel(excel_file_path: str, sheet_name: str = None):
    """Import UPS rates from Excel file"""
    print(f"📁 Importing UPS rates from: {excel_file_path}")
    
    if not os.path.exists(excel_file_path):
        print(f"❌ File not found: {excel_file_path}")
        return False
    
    supabase = DatabaseConfig.get_supabase_client()
    
    try:
        # Read Excel file - try different sheet options
        if sheet_name:
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
        else:
            # Try to read the 3rd sheet (index 2)
            try:
                df = pd.read_excel(excel_file_path, sheet_name=2)
            except:
                # If that fails, try sheet name "UPS" or "Sheet3"
                try:
                    df = pd.read_excel(excel_file_path, sheet_name="UPS")
                except:
                    df = pd.read_excel(excel_file_path, sheet_name="Sheet3")
        
        print(f"📊 Found {len(df)} rows in UPS sheet")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Clear existing UPS rates
        print("🗑️  Clearing existing UPS rates...")
        supabase.table('ups_rate').delete().neq('weight', 0).execute()
        
        imported_count = 0
        skipped_count = 0
        
        for index, row in df.iterrows():
            try:
                # Try different column name variations for weight
                weight_col = None
                for col in ['weight', 'Weight', 'Weight (lbs)', 'Weight(lbs)', 'lbs']:
                    if col in df.columns:
                        weight_col = col
                        break
                
                if not weight_col:
                    print(f"❌ No weight column found. Available columns: {list(df.columns)}")
                    return False
                
                # Get weight (assuming it's already in lbs for UPS)
                weight = float(row[weight_col])
                if pd.isna(weight) or weight <= 0:
                    skipped_count += 1
                    continue
                
                # Try different column name variations for rate components
                freight = 0
                fsc = 0
                gst = 0
                total = 0
                
                # Find freight column
                for col in ['freight', 'Freight', 'Freight Rate', 'Base Rate']:
                    if col in df.columns and not pd.isna(row[col]):
                        freight = float(row[col])
                        break
                
                # Find FSC column
                for col in ['fsc', 'FSC', 'Fuel Surcharge', 'Fuel']:
                    if col in df.columns and not pd.isna(row[col]):
                        fsc = float(row[col])
                        break
                
                # Find GST column
                for col in ['gst', 'GST', 'Tax', 'Tax Rate']:
                    if col in df.columns and not pd.isna(row[col]):
                        gst = float(row[col])
                        break
                
                # Find total column
                for col in ['total', 'Total', 'Total Rate', 'Total Cost']:
                    if col in df.columns and not pd.isna(row[col]):
                        total = float(row[col])
                        break
                
                # If total is 0, calculate it
                if total == 0 and (freight > 0 or fsc > 0 or gst > 0):
                    total = freight + fsc + gst
                
                # Insert into database
                rate_data = {
                    'weight': weight,
                    'freight': freight,
                    'fsc': fsc,
                    'gst': gst,
                    'total': total
                }
                
                supabase.table('ups_rate').insert(rate_data).execute()
                imported_count += 1
                
                if imported_count % 10 == 0:
                    print(f"   ✅ Imported {imported_count} UPS rates...")
                    
            except Exception as e:
                print(f"   ⚠️  Skipping row {index + 1} due to error: {e}")
                skipped_count += 1
                continue
        
        print(f"✅ Successfully imported {imported_count} UPS rates")
        if skipped_count > 0:
            print(f"⚠️  Skipped {skipped_count} rows")
        return True
        
    except Exception as e:
        print(f"❌ Error importing UPS rates: {e}")
        return False

def show_excel_info(excel_file_path: str):
    """Show information about the Excel file"""
    print(f"\n📋 Excel File Information: {excel_file_path}")
    print("=" * 50)
    
    try:
        # Get all sheet names
        xl_file = pd.ExcelFile(excel_file_path)
        print(f"📄 Sheets found: {xl_file.sheet_names}")
        
        for i, sheet_name in enumerate(xl_file.sheet_names):
            print(f"\n📊 Sheet {i+1}: '{sheet_name}'")
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
            print(f"   Rows: {len(df)}")
            print(f"   Columns: {list(df.columns)}")
            
            # Show first few rows
            if len(df) > 0:
                print(f"   Sample data:")
                print(df.head(3).to_string())
                
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")

def main():
    """Main function"""
    print("🚀 Excel Rate Import Tool")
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
    print("1. Import FedEx rates from Excel (2nd sheet)")
    print("2. Import UPS rates from Excel (3rd sheet)")
    print("3. Import both (FedEx + UPS)")
    print("4. Show Excel file information")
    print("5. Exit")
    
    while True:
        choice = input("\nSelect option (1-5): ").strip()
        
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
            show_excel_info(excel_file)
            
        elif choice == '5':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid option. Please select 1-5.")

if __name__ == "__main__":
    main() 