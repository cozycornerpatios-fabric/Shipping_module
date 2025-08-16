#!/usr/bin/env python3
"""
Calculate shipping rates for FedEx and UPS based on weight input
Usage: python calculate_shipping_rates.py
"""

import math
from services.carrier_rate_service import CarrierRateService
from config.database import DatabaseConfig

def round_up_to_nearest_half(weight):
    """Round up to nearest 0.5"""
    return math.ceil(weight * 2) / 2

def calculate_ups_dimensional_weight(length, width, height):
    """Calculate UPS dimensional weight using (l*w*h) / 5000 formula"""
    dim_weight_kg = (length * width * height) / 5000
    return round_up_to_nearest_half(dim_weight_kg)

def main():
    """Main function"""
    print("🚀 Shipping Rate Calculator")
    print("=" * 40)
    
    # Initialize services
    carrier_service = CarrierRateService()
    
    try:
        # Get input weight
        while True:
            try:
                input_weight = float(input("Enter weight (in kg): "))
                if input_weight <= 0:
                    print("❌ Weight must be greater than 0")
                    continue
                break
            except ValueError:
                print("❌ Please enter a valid number")
        
        # Get dimensions for UPS calculation
        print("\n📦 Enter package dimensions (in cm):")
        while True:
            try:
                length = float(input("Length (cm): "))
                width = float(input("Width (cm): "))
                height = float(input("Height (cm): "))
                
                if length <= 0 or width <= 0 or height <= 0:
                    print("❌ All dimensions must be greater than 0")
                    continue
                break
            except ValueError:
                print("❌ Please enter valid numbers")
        
        print("\n" + "=" * 50)
        print("📊 RATE CALCULATION RESULTS")
        print("=" * 50)
        
        # FedEx calculation
        print("\n📦 FedEx Rate:")
        fedex_weight = round_up_to_nearest_half(input_weight)
        print(f"   Input weight: {input_weight} kg")
        print(f"   Rounded weight for lookup: {fedex_weight} kg")
        
        # Use kg directly for FedEx lookup
        fedex_rate = carrier_service.get_fedex_rate_by_weight(fedex_weight)
        
        if fedex_rate:
            print(f"   FedEx Rate: ${fedex_rate.total:.2f}")
        else:
            print(f"   ❌ No FedEx rate found for weight {fedex_weight} kg")
        
        # UPS calculation
        print("\n📦 UPS Rate:")
        ups_dim_weight = calculate_ups_dimensional_weight(length, width, height)
        print(f"   Dimensions: {length} × {width} × {height} cm")
        print(f"   Dimensional weight: {ups_dim_weight} kg")
        
        # Use kg directly for UPS lookup
        ups_rate = carrier_service.get_ups_rate_by_weight(ups_dim_weight)
        
        if ups_rate:
            print(f"   UPS Rate: ${ups_rate.total:.2f}")
        else:
            print(f"   ❌ No UPS rate found for weight {ups_dim_weight} lbs")
        
        # Summary
        print("\n" + "=" * 50)
        print("📋 SUMMARY")
        print("=" * 50)
        
        if fedex_rate and ups_rate:
            if fedex_rate.total < ups_rate.total:
                savings = ups_rate.total - fedex_rate.total
                print(f"✅ FedEx is cheaper by ${savings:.2f}")
            else:
                savings = fedex_rate.total - ups_rate.total
                print(f"✅ UPS is cheaper by ${savings:.2f}")
        elif fedex_rate:
            print("✅ Only FedEx rate available")
        elif ups_rate:
            print("✅ Only UPS rate available")
        else:
            print("❌ No rates available for the given weights")
            
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main() 