#!/usr/bin/env python3
"""
Test script for the new shipping app structure
This script tests the basic functionality of the updated backend
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint"""
    print("\n🔍 Testing root endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"API Version: {data.get('version')}")
        print(f"Description: {data.get('description')}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_order():
    """Test creating a new order"""
    print("\n🔍 Testing order creation...")
    order_data = {
        "order_no": 1001,
        "length": 12.0,
        "width": 8.0,
        "height": 6.0,
        "weight": 5.5
    }
    try:
        response = requests.post(
            f"{BASE_URL}/api/shipping/orders",
            json=order_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_fedex_rate():
    """Test creating a FedEx rate"""
    print("\n🔍 Testing FedEx rate creation...")
    rate_data = {
        "weight": 6.0,
        "freight": 15.50,
        "fsc": 2.50,
        "gst": 1.25,
        "total": 19.25
    }
    try:
        response = requests.post(
            f"{BASE_URL}/api/carrier/rates/fedex",
            json=rate_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_ups_rate():
    """Test creating a UPS rate"""
    print("\n🔍 Testing UPS rate creation...")
    rate_data = {
        "weight": 6.0,
        "freight": 16.00,
        "fsc": 2.75,
        "gst": 1.30,
        "total": 20.05
    }
    try:
        response = requests.post(
            f"{BASE_URL}/api/carrier/rates/ups",
            json=rate_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_get_orders():
    """Test getting all orders"""
    print("\n🔍 Testing get all orders...")
    try:
        response = requests.get(f"{BASE_URL}/api/shipping/orders")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Orders found: {len(data.get('data', []))}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_get_rates():
    """Test getting all rates"""
    print("\n🔍 Testing get all rates...")
    try:
        response = requests.get(f"{BASE_URL}/api/carrier/rates")
        print(f"Status: {response.status_code}")
        data = response.json()
        fedex_count = len(data.get('data', {}).get('fedex', []))
        ups_count = len(data.get('data', {}).get('ups', []))
        print(f"FedEx rates: {fedex_count}, UPS rates: {ups_count}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_shipping_comparison():
    """Test shipping comparison"""
    print("\n🔍 Testing shipping comparison...")
    try:
        response = requests.get(f"{BASE_URL}/api/shipping/comparison")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Comparisons found: {len(data.get('data', []))}")
        if data.get('data'):
            print(f"Sample comparison: {data['data'][0]}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing New Shipping App Structure")
    print("=" * 50)
    
    tests = [
        test_health_check,
        test_root_endpoint,
        test_create_order,
        test_create_fedex_rate,
        test_create_ups_rate,
        test_get_orders,
        test_get_rates,
        test_shipping_comparison
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
            print("✅ PASSED")
        else:
            print("❌ FAILED")
        print("-" * 30)
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The new structure is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the server logs.")

if __name__ == "__main__":
    main() 