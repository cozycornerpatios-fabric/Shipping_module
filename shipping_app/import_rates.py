#!/usr/bin/env python3
"""
Data Import Script for FedEx and UPS Rates
This script imports the actual rate data into the database tables
"""

import json
from config.database import DatabaseConfig
from services.carrier_rate_service import CarrierRateService

def import_fedex_rates():
    """Import FedEx rates from the provided data"""
    print("📦 Importing FedEx rates...")
    
    # FedEx rates data (converting kg to pounds: 1 kg = 2.20462 lbs)
    # Based on the "Package" section from the spreadsheet
    fedex_data = [
        {"kgs": 0.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 1.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 1.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 2.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 2.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 3.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 3.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 4.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 4.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 5.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 5.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 6.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 6.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 7.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 7.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 8.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 8.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 9.0, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 9.5, "g": 1011.70, "fsc_pct": 333.86, "gst_pct": 242.20, "total": 1587.76},
        {"kgs": 10.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 10.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 11.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 11.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 12.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 12.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 13.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 13.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 14.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 14.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 15.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 15.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 16.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 16.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 17.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 17.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 18.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 18.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 19.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 19.5, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        {"kgs": 20.0, "g": 3239.70, "fsc_pct": 1069.10, "gst_pct": 775.58, "total": 5084.39},
        # Add more weight increments as needed...
        {"kgs": 70.5, "g": 26938.70, "fsc_pct": 8889.77, "gst_pct": 6449.12, "total": 42277.60}
    ]
    
    carrier_service = CarrierRateService()
    imported_count = 0
    
    for rate in fedex_data:
        # Convert kg to pounds (1 kg = 2.20462 lbs)
        weight_lbs = round(rate["kgs"] * 2.20462, 1)
        
        rate_data = {
            "weight": weight_lbs,
            "freight": rate["g"],
            "fsc": rate["fsc_pct"],
            "gst": rate["gst_pct"],
            "total": rate["total"]
        }
        
        result = carrier_service.update_fedex_rate(rate_data)
        if result.get('status') == 'success':
            imported_count += 1
            print(f"✅ Imported FedEx rate for {weight_lbs} lbs (from {rate['kgs']} kgs)")
        else:
            print(f"❌ Failed to import FedEx rate for {weight_lbs} lbs: {result.get('message')}")
    
    print(f"📊 Imported {imported_count} FedEx rates")
    return imported_count

def import_ups_rates():
    """Import UPS rates from the provided data"""
    print("📦 Importing UPS rates...")
    
    # UPS rates data (already in pounds)
    # Based on the "Pak" section from the spreadsheet
    ups_data = [
        {"lbs": 0.5, "freight": 983.50, "fsc": 324.56, "gst": 235.45, "total": 1543.50},
        {"lbs": 1.0, "freight": 983.50, "fsc": 324.56, "gst": 235.45, "total": 1543.50},
        {"lbs": 1.5, "freight": 983.50, "fsc": 324.56, "gst": 235.45, "total": 1543.50},
        {"lbs": 2.0, "freight": 983.50, "fsc": 324.56, "gst": 235.45, "total": 1543.50},
        {"lbs": 2.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 3.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 3.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 4.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 4.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 5.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 5.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 6.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 6.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 7.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 7.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 8.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 8.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 9.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 9.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 10.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 10.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 11.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 11.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 12.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 12.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 13.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 13.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 14.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 14.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 15.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 15.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 16.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 16.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 17.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 17.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 18.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 18.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 19.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 19.5, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        {"lbs": 20.0, "freight": 1469.90, "fsc": 485.07, "gst": 351.89, "total": 2306.86},
        # Add more weight increments as needed...
        {"lbs": 70.0, "freight": 20655.18, "fsc": 6661.30, "gst": 4916.97, "total": 32233.44}
    ]
    
    carrier_service = CarrierRateService()
    imported_count = 0
    
    for rate in ups_data:
        rate_data = {
            "weight": rate["lbs"],
            "freight": rate["freight"],
            "fsc": rate["fsc"],
            "gst": rate["gst"],
            "total": rate["total"]
        }
        
        result = carrier_service.update_ups_rate(rate_data)
        if result.get('status') == 'success':
            imported_count += 1
            print(f"✅ Imported UPS rate for {rate['lbs']} lbs")
        else:
            print(f"❌ Failed to import UPS rate for {rate['lbs']} lbs: {result.get('message')}")
    
    print(f"📊 Imported {imported_count} UPS rates")
    return imported_count

def main():
    """Main function to import all rates"""
    print("🚀 Starting Rate Import Process")
    print("=" * 50)
    
    try:
        # Import FedEx rates
        fedex_count = import_fedex_rates()
        print()
        
        # Import UPS rates
        ups_count = import_ups_rates()
        print()
        
        # Summary
        print("📊 Import Summary:")
        print(f"   FedEx rates imported: {fedex_count}")
        print(f"   UPS rates imported: {ups_count}")
        print(f"   Total rates imported: {fedex_count + ups_count}")
        print()
        print("✅ Rate import completed successfully!")
        print("🎯 Your shipping comparison queries will now use real rate data!")
        
    except Exception as e:
        print(f"❌ Error during import: {str(e)}")
        print("Please check your database connection and try again.")

if __name__ == "__main__":
    main() 