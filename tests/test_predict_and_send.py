import requests
import json

BASE_URL = "http://localhost:8000"

def test_predict_and_send_correct():
    """Test the combined predict and send endpoint CORRECTLY."""
    print("\n🚀 Testing Predict & Send Combined Endpoint (Correct Method)")
    print("-" * 50)
    
    # Your test email
    test_email = "gunag5127@gmail.com"
    
    # Create the complete request body as JSON
    request_body = {
        "to_emails": [test_email],  # Must be a list
        "customer_data": {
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
        },
        "subject": "[TEST] Combined Predict & Send",
        "additional_notes": "This is a test of the combined endpoint."
    }
    
    print(f"Sending request to: {BASE_URL}/api/v1/mail/send/predict-and-report")
    print(f"Request body:")
    print(json.dumps(request_body, indent=2))
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/mail/send/predict-and-report",
            json=request_body,  # This sends as JSON body
            timeout=30
        )
        
        print(f"\nResponse status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS!")
            print(json.dumps(data, indent=2))
            return True
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(f"Error details:")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def test_all_methods():
    """Test all email sending methods."""
    print("📧 Testing All Email Methods")
    print("=" * 60)
    
    test_email = "gunag5127@gmail.com"  # Your email
    
    print(f"Using test email: {test_email}")
    print("\n1. Testing /send endpoint (simple email)...")
    
    # Test 1: Simple email
    simple_email_data = {
        "to_emails": [test_email],
        "subject": "Simple Test from Churn AI",
        "body": "<h3>Test Email</h3><p>This is a simple test email.</p>"
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/api/v1/mail/send", json=simple_email_data)
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            print("   ✅ Simple email sent!")
        else:
            print(f"   ❌ Failed: {resp.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n2. Testing /send/churn-report endpoint...")
    
    # Test 2: Churn report with prediction
    churn_report_data = {
        "to_emails": [test_email],
        "customer_data": {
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
        },
        "subject": "[TEST] Churn Analysis Report",
        "additional_notes": "Test report generated for demonstration."
    }
    
    try:
        resp = requests.post(
            f"{BASE_URL}/api/v1/mail/send/churn-report",
            json=churn_report_data
        )
        print(f"   Status: {resp.status_code}")
        if resp.status_code == 200:
            print("   ✅ Churn report email queued!")
            data = resp.json()
            pred = data.get('prediction', {})
            if pred:
                print(f"   📊 Prediction: {pred.get('prediction')} ({pred.get('churn_probability', 0):.1%})")
        else:
            print(f"   ❌ Failed: {resp.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n3. Testing /send/predict-and-report endpoint...")
    test_predict_and_send_correct()

def curl_examples():
    """Show curl examples for testing."""
    print("\n📋 CURL Examples for Testing")
    print("=" * 60)
    
    test_email = "gunag5127@gmail.com"
    
    print(f"\n1. Test email configuration:")
    print(f"   curl {BASE_URL}/api/v1/mail/test")
    
    print(f"\n2. Send simple email:")
    print(f"""   curl -X POST {BASE_URL}/api/v1/mail/send \\
      -H "Content-Type: application/json" \\
      -d '{{
        "to_emails": ["{test_email}"],
        "subject": "Test Email",
        "body": "This is a test email"
      }}'""")
    
    print(f"\n3. Send churn report:")
    print(f"""   curl -X POST {BASE_URL}/api/v1/mail/send/churn-report \\
      -H "Content-Type: application/json" \\
      -d '{{
        "to_emails": ["{test_email}"],
        "customer_data": {{
          "customer_id": "TEST_001",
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
        }},
        "subject": "Test Report",
        "additional_notes": "Test notes"
      }}'""")
    
    print(f"\n4. Send predict and report:")
    print(f"""   curl -X POST {BASE_URL}/api/v1/mail/send/predict-and-report \\
      -H "Content-Type: application/json" \\
      -d '{{
        "to_emails": ["{test_email}"],
        "customer_data": {{
          "customer_id": "TEST_002",
          "gender": "Female",
          "SeniorCitizen": 0,
          "Partner": "Yes",
          "Dependents": "Yes",
          "tenure": 36,
          "PhoneService": "Yes",
          "InternetService": "DSL",
          "Contract": "Two year",
          "PaperlessBilling": "No",
          "PaymentMethod": "Bank transfer",
          "MonthlyCharges": 55.75,
          "TotalCharges": 2007.0
        }},
        "subject": "Predict & Send Test",
        "additional_notes": "Testing combined endpoint"
      }}'""")

if __name__ == "__main__":
    print("🔧 Email System Testing Tool")
    print("=" * 60)
    
    print("\nChoose option:")
    print("1. Test predict-and-send endpoint (correct method)")
    print("2. Test all email methods")
    print("3. Show curl examples")
    print("4. Check if email is configured")
    
    choice = input("\nEnter choice (1-4): ")
    
    if choice == "1":
        test_predict_and_send_correct()
    elif choice == "2":
        test_all_methods()
    elif choice == "3":
        curl_examples()
    elif choice == "4":
        try:
            resp = requests.get(f"{BASE_URL}/api/v1/mail/test")
            print(f"\nEmail configuration:")
            print(json.dumps(resp.json(), indent=2))
        except:
            print("❌ Cannot connect to server")
    
    print("\n" + "=" * 60)
    print("💡 Note: For emails to actually send, configure SMTP in .env file")
    print("   Or use local SMTP: python -m smtpd -c DebuggingServer -n localhost:1025")