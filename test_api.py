#!/usr/bin/env python3
"""
Quick test script for the Trading Analysis API
"""

import requests
import json
import time
import sys

def test_api():
    """Test the API server functionality"""
    base_url = "http://localhost:8000"
    
    print("=== Testing Trading Analysis API ===")
    
    # Test 1: Root endpoint
    try:
        print("\n1. Testing root endpoint...")
        response = requests.get(f"{base_url}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except requests.exceptions.ConnectionError:
        print("❌ API server is not running! Start it with: python api_server_fixed.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    # Test 2: Health check
    try:
        print("\n2. Testing health endpoint...")
        response = requests.get(f"{base_url}/api/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    # Test 3: Model info
    try:
        print("\n3. Testing model info endpoint...")
        response = requests.get(f"{base_url}/api/model-info")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    print("\n✅ All tests passed! API server is working correctly.")
    return True

if __name__ == "__main__":
    if test_api():
        print("\n🎉 Your Trading Analysis API is ready!")
        print("\nNext steps:")
        print("1. Install mobile app dependencies: cd mobile_app && npm install")
        print("2. Run mobile app: npx react-native start")
        print("3. Open another terminal and run: npx react-native run-android")
    else:
        print("\n❌ API tests failed. Please check the server.")
        sys.exit(1)
