#!/usr/bin/env python3
"""
Import FedEx and UPS rates from CSV files
Usage: python import_csv_rates.py
"""

import csv
import os
from config.database import DatabaseConfig
from supabase import create_client, Client

def import_fedex_rates_from_csv(csv_file_path: str):
    """Import FedEx rates from CSV file"""
    print(f"📁 Importing FedEx rates from: {csv_file_path}")
    
    if not os.path.exists(csv_file_path):
        print(f"❌ File not found: {csv_file_path}")
        return False
    
    supabase = DatabaseConfig.get_supabase_client()
    
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Clear existing FedEx rates
            print("🗑️  Clearing existing FedEx rates...")
            supabase.table('fedex_rate').delete().neq('weight', 0).execute()
            
            imported_count = 0
            for row in reader:
                try:
                    # Convert kg to lbs (1 kg = 2.20462 lbs)
                    weight_kg = float(row.get('weight', row.get('kgs', 0)))
                    weight_lbs = round(weight_kg * 2.20462, 2)
                    
                    # Extract rate components
                    freight = float(row.get('freight', row.get('g', 0)))
                    fsc = float(row.get('fsc', row.get('fsc_pct', 0)))
                    gst = float(row.get('gst', row.get('gst_pct', 0)))
                    total = float(row.get('total', 0))
                    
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
                        
                except (ValueError, KeyError) as e:
                    print(f"   ⚠️  Skipping row due to error: {e}")
                    continue
            
            print(f"✅ Successfully imported {imported_count} FedEx rates")
            return True
            
    except Exception as e:
        print(f"❌ Error importing FedEx rates: {e}")
        return False

def import_ups_rates_from_csv(csv_file_path: str):
    """Import UPS rates from CSV file"""
    print(f"📁 Importing UPS rates from: {csv_file_path}")
    
    if not os.path.exists(csv_file_path):
        print(f"❌ File not found: {csv_file_path}")
        return False
    
    supabase = DatabaseConfig.get_supabase_client()
    
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Clear existing UPS rates
            print("🗑️  Clearing existing UPS rates...")
            supabase.table('ups_rate').delete().neq('weight', 0).execute()
            
            imported_count = 0
            for row in reader:
                try:
                    # Get weight (assuming it's already in lbs for UPS)
                    weight = float(row.get('weight', 0))
                    
                    # Extract rate components
                    freight = float(row.get('freight', 0))
                    fsc = float(row.get('fsc', 0))
                    gst = float(row.get('gst', 0))
                    total = float(row.get('total', 0))
                    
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
                        
                except (ValueError, KeyError) as e:
                    print(f"   ⚠️  Skipping row due to error: {e}")
                    continue
            
            print(f"✅ Successfully imported {imported_count} UPS rates")
            return True
            
    except Exception as e:
        print(f"❌ Error importing UPS rates: {e}")
        return False

def show_csv_format():
    """Show the expected CSV format"""
    print("\n📋 Expected CSV Format:")
    print("=" * 50)
    
    print("\n📦 FedEx CSV Format (weights in kg):")
    print("weight,freight,fsc,gst,total")
    print("0.5,25.50,8.50,2.55,36.55")
    print("1.0,30.00,10.00,3.00,43.00")
    print("1.5,35.00,11.67,3.50,50.17")
    
    print("\n📦 UPS CSV Format (weights in lbs):")
    print("weight,freight,fsc,gst,total")
    print("1,28.00,9.33,2.80,40.13")
    print("2,32.00,10.67,3.20,45.87")
    print("3,36.00,12.00,3.60,51.60")
    
    print("\n💡 Alternative column names:")
    print("   FedEx: kgs,g,fsc_pct,gst_pct,total")
    print("   UPS: weight,freight,fsc,gst,total")

def main():
    """Main function"""
    print("🚀 CSV Rate Import Tool")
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
    
    print("\n📁 CSV Import Options:")
    print("1. Import FedEx rates from CSV")
    print("2. Import UPS rates from CSV")
    print("3. Import both (FedEx + UPS)")
    print("4. Show CSV format")
    print("5. Exit")
    
    while True:
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            csv_file = input("Enter FedEx CSV file path: ").strip()
            if csv_file:
                import_fedex_rates_from_csv(csv_file)
                
        elif choice == '2':
            csv_file = input("Enter UPS CSV file path: ").strip()
            if csv_file:
                import_ups_rates_from_csv(csv_file)
                
        elif choice == '3':
            fedex_file = input("Enter FedEx CSV file path: ").strip()
            ups_file = input("Enter UPS CSV file path: ").strip()
            
            if fedex_file:
                import_fedex_rates_from_csv(fedex_file)
            if ups_file:
                import_ups_rates_from_csv(ups_file)
                
        elif choice == '4':
            show_csv_format()
            
        elif choice == '5':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid option. Please select 1-5.")

if __name__ == "__main__":
    main() 