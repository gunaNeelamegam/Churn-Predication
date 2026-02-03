import requests
import pandas as pd
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print("Health check:", response.json())
    return response.status_code == 200

def test_single_prediction():
    """Test single prediction endpoint."""
    # Example data - adjust based on your model features
    test_data = {
        "tenure": 12,
        "MonthlyCharges": 70.35,
        "TotalCharges": 844.2,
        "Contract": "Month-to-month",
        "PaymentMethod": "Electronic check",
        "PaperlessBilling": "Yes",
        "gender": "Male",
        "SeniorCitizen": 0,
        "Partner": "No",
        "Dependents": "No",
        "PhoneService": "Yes",
        "MultipleLines": "No",
        "InternetService": "DSL",
        "OnlineSecurity": "No",
        "OnlineBackup": "No",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "No",
        "StreamingMovies": "No"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/predict", json=test_data)
    print("Single prediction:", response.json())
    return response.status_code == 200

def test_auth():
    """Test authentication."""
    # Register (optional)
    register_data = {
        "email": "test@example.com",
        "password": "test123",
        "confirm_password": "test123",
        "name": "Test User"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=register_data)
    print("Register:", response.status_code, response.json())
    
    # Login
    login_data = {
        "username": "test@example.com",
        "password": "test123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/login", data=login_data)
    print("Login:", response.status_code, response.json())
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test protected endpoint
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        print("Current user:", response.json())
        
        return True
    return False

if __name__ == "__main__":
    print("Testing migrated FastAPI application...")
    print("-" * 50)
    
    # Test endpoints
    try:
        print("1. Testing health endpoint...")
        test_health()
        
        print("\n2. Testing single prediction...")
        test_single_prediction()
        
        print("\n3. Testing authentication...")
        test_auth()
        
        print("\n✅ All tests completed!")
        print("\nNext steps:")
        print("1. Copy your existing model files to models/ directory")
        print("2. Update MODEL_PATH, PREPROCESSOR_PATH, METADATA_PATH in .env")
        print("3. Test with your actual data")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure the server is running: uvicorn app.main:app --reload")