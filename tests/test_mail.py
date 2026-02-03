import requests
import json
import os

BASE_URL = "http://localhost:8000"

def test_email_config_endpoint():
    """Test email configuration endpoint."""
    print("🔧 Testing Email Configuration Endpoint")
    print("-" * 40)
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/mail/test")
        if response.status_code == 200:
            data = response.json()
            print("✅ Configuration endpoint working!")
            
            config = data.get("email_config", {})
            if config.get("connection_successful"):
                print("   ✅ SMTP connection successful")
            else:
                print(f"   ⚠️  SMTP connection issue: {config.get('message', config.get('error', 'Unknown'))}")
            
            print(f"   Server: {config.get('smtp_server')}")
            print(f"   From: {config.get('from_email')}")
            return True
        else:
            print(f"❌ Endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_simple_email():
    """Test sending a simple email."""
    print("\n📨 Testing Simple Email Sending")
    print("-" * 40)
    
    # Use a test email (you can change this)
    test_email = "gunag5127@gmail.com"  # Replace with your email for testing
    
    email_data = {
        "to_emails": [test_email],
        "subject": "Test Email from Churn AI System",
        "body": """
        <html>
        <body>
            <h2>Test Email</h2>
            <p>This is a test email from the Churn AI System.</p>
            <p>If you received this, the email system is working correctly!</p>
            <hr>
            <p><small>Sent via FastAPI Email Service</small></p>
        </body>
        </html>
        """
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/mail/send",
            json=email_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Email sent successfully!")
            print(f"   Success: {data.get('success')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Recipients: {data.get('recipients')}")
            print(f"\n📧 Email should arrive at: {test_email}")
            return True
        else:
            print(f"❌ Failed to send email: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_churn_report_email():
    """Test sending a churn report email with PDF attachment."""
    print("\n📊 Testing Churn Report Email (with PDF)")
    print("-" * 40)
    
    test_email = "gunag5127@gmail.com"  # Replace with your email
    
    # Sample customer data
    customer_data = {
        "customer_id": "CUST_001",
        "gender": "Female",
        "SeniorCitizen": 1,
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": 24,
        "PhoneService": "Yes",
        "InternetService": "Fiber optic",
        "Contract": "One year",
        "PaperlessBilling": "No",
        "PaymentMethod": "Credit card (automatic)",
        "MonthlyCharges": 89.10,
        "TotalCharges": 2138.4
    }
    
    report_data = {
        "to_emails": [test_email],
        "customer_data": customer_data,
        "subject": "[TEST] Churn Analysis Report - Customer CUST_001",
        "additional_notes": "This is a test report generated for demonstration purposes."
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/mail/send/churn-report",
            json=report_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Churn report email queued!")
            print(f"   Success: {data.get('success')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Recipients: {data.get('recipients')}")
            
            # Show prediction details
            prediction = data.get('prediction', {})
            if prediction:
                print(f"\n📈 Prediction included in email:")
                print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
                print(f"   Prediction: {prediction.get('prediction', 'Unknown')}")
            
            print(f"\n📧 Email with PDF report will be sent to: {test_email}")
            return True
        else:
            print(f"❌ Failed to send churn report: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_bulk_report_email():
    """Test sending bulk prediction results via email."""
    print("\n📦 Testing Bulk Report Email")
    print("-" * 40)
    
    test_email = "gunag5127@gmail.com"  # Replace with your email
    
    # Sample bulk predictions data
    predictions_data = [
        {
            "customer_id": "CUST_001",
            "churn_probability": 0.75,
            "churn_label": 1,
            "gender": "Female",
            "Contract": "Month-to-month",
            "MonthlyCharges": 89.10
        },
        {
            "customer_id": "CUST_002",
            "churn_probability": 0.25,
            "churn_label": 0,
            "gender": "Male",
            "Contract": "Two year",
            "MonthlyCharges": 45.50
        },
        {
            "customer_id": "CUST_003",
            "churn_probability": 0.60,
            "churn_label": 1,
            "gender": "Female",
            "Contract": "One year",
            "MonthlyCharges": 75.25
        }
    ]
    
    bulk_data = {
        "to_emails": [test_email],
        "predictions_data": predictions_data,
        "original_filename": "test_customers.csv"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/mail/send/bulk-report",
            json=bulk_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Bulk report email queued!")
            print(f"   Success: {data.get('success')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Records: {data.get('records')}")
            print(f"   Recipients: {data.get('recipients')}")
            print(f"\n📧 Email with CSV attachment will be sent to: {test_email}")
            return True
        else:
            print(f"❌ Failed to send bulk report: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_predict_and_send():
    """Test the combined predict and send endpoint."""
    print("\n🚀 Testing Predict & Send Combined Endpoint")
    print("-" * 40)
    
    test_email = "gunag5127@gmail.com"  # Replace with your email
    
    customer_data = {
        "customer_id": "CUST_TEST_001",
        "gender": "Male",
        "SeniorCitizen": 0,
        "Partner": "No",
        "Dependents": "No",
        "tenure": 12,
        "PhoneService": "Yes",
        "InternetService": "DSL",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 70.35,
        "TotalCharges": 844.2
    }
    
    # Using query parameters for this endpoint
    params = {
        "to_emails": test_email,
        "subject": "[TEST] Combined Predict & Send",
        "additional_notes": "This is a test of the combined endpoint."
    }
    
    try:
        # Note: This endpoint uses query parameters, so we need to pass them differently
        # First, let's test the API endpoint format
        response = requests.post(
            f"{BASE_URL}/api/v1/mail/send/predict-and-report",
            params={
                "to_emails": [test_email],
                "subject": "[TEST] Combined Predict & Send",
                "additional_notes": "Test notes"
            },
            json=customer_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Predict & send successful!")
            print(f"   Success: {data.get('success')}")
            print(f"   Message: {data.get('message')}")
            
            prediction = data.get('prediction', {})
            if prediction:
                print(f"\n📊 Prediction Details:")
                print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
                print(f"   Will Churn: {'Yes' if prediction.get('churn_label') == 1 else 'No'}")
            
            print(f"\n📧 Email will be sent to: {test_email}")
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def interactive_test():
    """Interactive test menu."""
    print("\n" + "=" * 60)
    print("📧 EMAIL SYSTEM TEST SUITE")
    print("=" * 60)
    
    # First check if server is running
    try:
        requests.get(f"{BASE_URL}", timeout=2)
        print("✅ Server is running!")
    except:
        print("❌ Server is not running!")
        print("💡 Start the server: uvicorn app.main:app --reload")
        return
    
    print("\nChoose tests to run:")
    print("1. ✅ Test email configuration")
    print("2. 📨 Test simple email sending")
    print("3. 📊 Test churn report email (with PDF)")
    print("4. 📦 Test bulk report email (with CSV)")
    print("5. 🚀 Test predict & send combined")
    print("6. 🔄 Run all tests")
    print("0. ↩️  Exit")
    
    choice = input("\nEnter your choice (0-6): ")
    
    if choice == "1":
        test_email_config_endpoint()
    elif choice == "2":
        test_simple_email()
    elif choice == "3":
        test_churn_report_email()
    elif choice == "4":
        test_bulk_report_email()
    elif choice == "5":
        test_predict_and_send()
    elif choice == "6":
        print("\n" + "=" * 60)
        print("Running all email tests...")
        print("=" * 60)
        test_email_config_endpoint()
        test_simple_email()
        test_churn_report_email()
        test_bulk_report_email()
        test_predict_and_send()
    elif choice == "0":
        print("Exiting...")
        return
    else:
        print("Invalid choice!")
    
    # Ask to continue
    if choice != "0":
        cont = input("\nRun another test? (y/n): ")
        if cont.lower() == 'y':
            interactive_test()

if __name__ == "__main__":
    interactive_test()