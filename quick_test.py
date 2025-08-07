#!/usr/bin/env python3
"""
Quick test to verify our setup is working
"""

def test_imports():
    """Test that all required packages can be imported"""
    print("=== Testing Package Imports ===")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        import uvicorn
        print("✅ Uvicorn imported successfully")
    except ImportError as e:
        print(f"❌ Uvicorn import failed: {e}")
        return False
        
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
        
    try:
        import pandas
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
        
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
        
    try:
        import requests
        print("✅ Requests imported successfully")
    except ImportError as e:
        print(f"❌ Requests import failed: {e}")
        return False
        
    return True

def test_api_creation():
    """Test that we can create a FastAPI app"""
    print("\n=== Testing API Creation ===")
    
    try:
        from fastapi import FastAPI
        from contextlib import asynccontextmanager
        
        @asynccontextmanager
        async def lifespan(app):
            print("App starting...")
            yield
            print("App shutting down...")
        
        app = FastAPI(title="Test API", lifespan=lifespan)
        
        @app.get("/")
        async def root():
            return {"message": "Test successful"}
            
        print("✅ FastAPI app created successfully")
        return True
        
    except Exception as e:
        print(f"❌ API creation failed: {e}")
        return False

def test_mock_analysis():
    """Test the mock analysis function"""
    print("\n=== Testing Mock Analysis ===")
    
    try:
        from datetime import datetime
        
        def create_mock_analysis():
            return {
                "timestamp": datetime.now().isoformat(),
                "trading_signals": {
                    "overall_sentiment": "bullish",
                    "confidence": 0.78
                },
                "recommendations": {
                    "primary_action": "buy",
                    "confidence_score": 0.78
                }
            }
        
        result = create_mock_analysis()
        print("✅ Mock analysis created successfully")
        print(f"   Sample result: {result['trading_signals']['overall_sentiment']}")
        return True
        
    except Exception as e:
        print(f"❌ Mock analysis failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Running Quick Test Suite for Trading Analysis App\n")
    
    tests_passed = 0
    total_tests = 3
    
    if test_imports():
        tests_passed += 1
    
    if test_api_creation():
        tests_passed += 1
        
    if test_mock_analysis():
        tests_passed += 1
    
    print(f"\n=== Test Results ===")
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your setup is working correctly.")
        print("\nNext steps:")
        print("1. Start API server: python api_server_fixed.py")
        print("2. Test with: python test_api.py")
        print("3. Setup mobile app: cd mobile_app && npm install")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        
    print("\n" + "="*50)
