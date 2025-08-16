#!/usr/bin/env python3
"""
Simple Dimension Test Script
Input length, width, height and get shipping comparison results
"""

import requests
import json
import time

# Base URL for the API
BASE_URL = "http://localhost:5000"

def test_dimensions():
    """Test shipping comparison with user input dimensions"""
    print("📦 Shipping Dimension Test")
    print("=" * 40)
    
    # Get user input
    try:
        length = float(input("Enter length (inches): "))
        width = float(input("Enter width (inches): "))
        height = float(input("Enter height (inches): "))
    except ValueError:
        print("❌ Please enter valid numbers")
        return
    
    # Create unique order number using timestamp
    order_no = int(time.time() * 1000) % 100000  # Last 5 digits of timestamp
    
    # Calculate weights using carrier-specific formulas
    # FedEx: (l*w*h) / 6000 (in kg)
    # UPS: (l*w*h) / 5000 (in kg)
    # Convert inches to cm first (1 inch = 2.54 cm)
    length_cm = length * 2.54
    width_cm = width * 2.54
    height_cm = height * 2.54
    
    fedex_dim_weight_kg = (length_cm * width_cm * height_cm) / 6000
    ups_dim_weight_kg = (length_cm * width_cm * height_cm) / 5000
    
    # Round up to nearest 0.5 or integer
    def round_up_to_nearest_half(weight):
        return round(weight * 2) / 2
    
    fedex_dim_weight_kg = round_up_to_nearest_half(fedex_dim_weight_kg)
    ups_dim_weight_kg = round_up_to_nearest_half(ups_dim_weight_kg)
    
    # Use the higher dimensional weight as the actual weight for testing
    actual_weight_kg = max(fedex_dim_weight_kg, ups_dim_weight_kg)
    
    # Create order data
    order_data = {
        "order_no": order_no,
        "length": length,
        "width": width,
        "height": height,
        "weight": actual_weight_kg
    }
    
    print(f"\n📏 Package Dimensions:")
    print(f"   Length: {length} inches")
    print(f"   Width: {width} inches")
    print(f"   Height: {height} inches")
    print(f"   Calculated Weight: {actual_weight_kg} kg")
    
    # Calculate dimensional weights for display
    print(f"\n⚖️  Weight Calculations:")
    print(f"   FedEx Dimensional Weight: {fedex_dim_weight_kg} kg")
    print(f"   UPS Dimensional Weight: {ups_dim_weight_kg} kg")
    print(f"   Using Higher Weight: {actual_weight_kg} kg")
    
    try:
        # Create the order
        print(f"\n🔄 Creating test order #{order_no}...")
        response = requests.post(
            f"{BASE_URL}/api/shipping/orders",
            json=order_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            print("✅ Order created successfully")
            
            # Get shipping comparison
            print(f"\n🔄 Calculating shipping comparison...")
            comparison_response = requests.get(f"{BASE_URL}/api/shipping/comparison/{order_no}")
            
            if comparison_response.status_code == 200:
                data = comparison_response.json()
                if data.get('data') and len(data['data']) > 0:
                    result = data['data'][0]  # Get first result from the list
                    print(f"\n📊 Shipping Comparison Results:")
                    print(f"   Order Number: {result['order_no']}")
                    print(f"   Actual Weight: {result['actual_weight']} kg")
                    print(f"   Dimensional Weight (rounded): {result['dim_weight_rounded']} kg")
                    print(f"   Billable Weight: {result['billable_weight']} kg")
                    print(f"   FedEx Total: ${result['fedex_total']:.2f}" if result['fedex_total'] else "   FedEx Total: N/A")
                    print(f"   UPS Total: ${result['ups_total']:.2f}" if result['ups_total'] else "   UPS Total: N/A")
                    print(f"   Comparison: {result['comparison']}")
                else:
                    print("❌ No comparison data returned")
                    print("Response data:", data)
            else:
                print(f"❌ Failed to get comparison: {comparison_response.status_code}")
                print(comparison_response.text)
                
        else:
            print(f"❌ Failed to create order: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the server is running:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🚀 Simple Dimension Test")
    print("Enter package dimensions to test shipping comparison")
    print()
    
    while True:
        test_dimensions()
        
        print("\n" + "=" * 40)
        again = input("Test another package? (y/n): ").lower().strip()
        if again != 'y':
            break
    
    print("👋 Thanks for testing!")

if __name__ == "__main__":
    main() 