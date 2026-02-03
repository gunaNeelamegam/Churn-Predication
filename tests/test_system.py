import requests
import json
import os

BASE_URL = "http://localhost:8000"

def test_all_endpoints():
    """Test all major endpoints of the system."""
    print("🧪 Testing Complete Churn AI System")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Health endpoint
    total_tests += 1
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health")
        if response.status_code == 200:
            print("✅ Health endpoint: PASSED")
            tests_passed += 1
        else:
            print("❌ Health endpoint: FAILED")
    except:
        print("❌ Health endpoint: FAILED")
    
    # Test 2: Model status
    total_tests += 1
    try:
        response = requests.get(f"{BASE_URL}/api/v1/model/status")
        if response.status_code == 200:
            print("✅ Model status: PASSED")
            tests_passed += 1
        else:
            print("❌ Model status: FAILED")
    except:
        print("❌ Model status: FAILED")
    
    # Test 3: Single prediction
    total_tests += 1
    try:
        test_data = {
            "gender": "Male",
            "SeniorCitizen": 0,
            "Partner": "No",
            "Dependents": "No",
            "tenure": 12.0,
            "PhoneService": "Yes",
            "InternetService": "DSL",
            "Contract": "Month-to-month",
            "PaperlessBilling": "Yes",
            "PaymentMethod": "Electronic check",
            "MonthlyCharges": 70.35,
            "TotalCharges": 844.2
        }
        response = requests.post(f"{BASE_URL}/api/v1/predict", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Single prediction: PASSED (Churn prob: {result['churn_probability']:.2%})")
            tests_passed += 1
        else:
            print("❌ Single prediction: FAILED")
    except:
        print("❌ Single prediction: FAILED")
    
    # Test 4: Dashboard endpoint
    total_tests += 1
    try:
        response = requests.get(f"{BASE_URL}/api/v1/dashboard")
        if response.status_code == 200:
            print("✅ Dashboard endpoint: PASSED")
            tests_passed += 1
        else:
            print("⚠️ Dashboard endpoint: No data (expected if no sample data)")
    except:
        print("⚠️ Dashboard endpoint: Error")
    
    # Test 5: Report generation
    total_tests += 1
    try:
        customer_data = {
            "gender": "Female",
            "SeniorCitizen": 1,
            "Partner": "Yes",
            "Dependents": "No",
            "tenure": 24.0,
            "PhoneService": "Yes",
            "InternetService": "Fiber optic",
            "Contract": "One year",
            "PaperlessBilling": "No",
            "PaymentMethod": "Credit card (automatic)",
            "MonthlyCharges": 89.10,
            "TotalCharges": 2138.4
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/report/generate/CUST_001",
            json=customer_data
        )
        if response.status_code == 200:
            print("✅ Report generation: PASSED")
            tests_passed += 1
        else:
            print("⚠️ Report generation: Service not available")
    except:
        print("⚠️ Report generation: Error")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! System is working correctly.")
    else:
        print("⚠️ Some tests failed or were skipped.")
    
    print("\n🚀 Next steps:")
    print("1. Test bulk prediction with a CSV file")
    print("2. Set up authentication (optional)")
    print("3. Add sample data to data/ directory for dashboard")
    print("4. Create frontend templates")

def test_bulk_prediction():
    """Test bulk prediction with a sample CSV."""
    print("\n📦 Testing Bulk Prediction")
    print("-" * 40)
    
    # Create sample CSV data
    csv_data = """gender,SeniorCitizen,Partner,Dependents,tenure,PhoneService,InternetService,Contract,PaperlessBilling,PaymentMethod,MonthlyCharges,TotalCharges
Male,0,No,No,12,Yes,DSL,Month-to-month,Yes,Electronic check,70.35,844.2
Female,0,Yes,No,34,Yes,Fiber optic,One year,No,Credit card (automatic),89.10,3029.4
Male,1,No,No,2,Yes,Fiber optic,Month-to-month,Yes,Electronic check,99.65,199.3
Female,0,Yes,Yes,45,Yes,DSL,Two year,No,Bank transfer (automatic),59.85,2693.25"""
    
    # Save to temporary file
    with open("test_bulk.csv", "w") as f:
        f.write(csv_data)
    
    try:
        with open("test_bulk.csv", "rb") as f:
            files = {"file": ("test_bulk.csv", f, "text/csv")}
            response = requests.post(f"{BASE_URL}/api/v1/predict/bulk", files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Bulk prediction: PASSED")
            print(f"   Records processed: {result['total_records']}")
            print(f"   Churn predictions: {result['churn_count']}")
            print(f"   Download file: {result['download_file']}")
            
            # Test download
            download_response = requests.get(
                f"{BASE_URL}/api/v1/download/{result['download_file']}"
            )
            if download_response.status_code == 200:
                print("✅ File download: PASSED")
            else:
                print("⚠️ File download: Failed")
        else:
            print(f"❌ Bulk prediction: FAILED - {response.json()}")
    except Exception as e:
        print(f"❌ Bulk prediction error: {e}")
    finally:
        # Clean up
        if os.path.exists("test_bulk.csv"):
            os.remove("test_bulk.csv")

if __name__ == "__main__":
    try:
        # Check if server is running
        requests.get(f"{BASE_URL}", timeout=2)
        
        print("🌐 Server is running!\n")
        test_all_endpoints()
        
        print("\n" + "=" * 60)
        print("Want to test bulk prediction? (requires CSV file upload)")
        choice = input("Run bulk prediction test? (y/n): ")
        
        if choice.lower() == 'y':
            test_bulk_prediction()
        
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running!")
        print("💡 Start with: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"❌ Error: {e}")