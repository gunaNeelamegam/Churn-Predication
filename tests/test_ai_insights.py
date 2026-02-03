# import requests
# import json
# import os

# BASE_URL = "http://localhost:8000"

# def test_ai_models_status():
#     """Test AI models status endpoint."""
#     print("🤖 Testing AI Models Status")
#     print("-" * 40)
    
#     try:
#         response = requests.get(f"{BASE_URL}/api/v1/ai/models/status")
#         if response.status_code == 200:
#             data = response.json()
#             print("✅ AI models status retrieved successfully!")
            
#             status = data.get("status", {})
#             config = status.get("configuration", {})
            
#             print(f"\n📊 Configuration:")
#             print(f"   Hugging Face enabled: {config.get('huggingface_enabled')}")
#             print(f"   OpenAI enabled: {config.get('openai_enabled')}")
#             print(f"   Ollama enabled: {config.get('ollama_enabled')}")
#             print(f"   Total models: {config.get('total_models')}")
            
#             print(f"\n🤖 Available Models:")
#             for model_name, model_info in status.items():
#                 if model_name != "configuration":
#                     available = "✅" if model_info.get("available") else "❌"
#                     print(f"   {available} {model_name}: {model_info.get('type')}")
            
#             return True
#         else:
#             print(f"❌ Failed: {response.status_code}")
#             print(f"   Error: {response.text}")
#             return False
#     except Exception as e:
#         print(f"❌ Request failed: {e}")
#         return False

# def test_ai_insights():
#     """Test AI insights generation."""
#     print("\n💡 Testing AI Insights Generation")
#     print("-" * 40)
    
#     customer_data = {
#         "customer_id": "CUST_AI_001",
#         "gender": "Female",
#         "SeniorCitizen": 1,
#         "Partner": "Yes",
#         "Dependents": "No",
#         "tenure": 6,
#         "PhoneService": "Yes",
#         "InternetService": "Fiber optic",
#         "Contract": "Month-to-month",
#         "PaperlessBilling": "Yes",
#         "PaymentMethod": "Electronic check",
#         "MonthlyCharges": 95.75,
#         "TotalCharges": 574.5
#     }
    
#     try:
#         response = requests.post(
#             f"{BASE_URL}/api/v1/ai/insights",
#             json=customer_data
#         )
        
#         if response.status_code == 200:
#             data = response.json()
#             print("✅ AI insights generated successfully!")
            
#             prediction = data.get("prediction", {})
#             insights = data.get("insights", {})
            
#             print(f"\n📊 Prediction:")
#             print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
#             print(f"   Prediction: {prediction.get('prediction')}")
            
#             print(f"\n🔍 Basic Insights:")
#             basic = insights.get("basic_insights", {})
#             print(f"   Risk Level: {basic.get('risk_level')}")
#             print(f"   Key Factors: {', '.join(basic.get('key_factors', []))}")
            
#             ai_enhanced = insights.get("ai_enhanced", {})
#             if ai_enhanced:
#                 print(f"\n🤖 AI-Enhanced Insights:")
#                 for model, content in ai_enhanced.items():
#                     print(f"\n   Model: {model}")
#                     print(f"   Insights: {content.get('insights', '')[:100]}...")
#             else:
#                 print(f"\n⚠️ No AI models available for enhanced insights")
            
#             return True
#         else:
#             print(f"❌ Failed: {response.status_code}")
#             print(f"   Error: {response.text}")
#             return False
#     except Exception as e:
#         print(f"❌ Request failed: {e}")
#         return False

# def test_ai_explanation():
#     """Test AI explanation generation."""
#     print("\n📚 Testing AI Explanation Generation")
#     print("-" * 40)
    
#     customer_data = {
#         "gender": "Male",
#         "SeniorCitizen": 0,
#         "Partner": "No",
#         "Dependents": "No",
#         "tenure": 24,
#         "PhoneService": "Yes",
#         "InternetService": "DSL",
#         "Contract": "Two year",
#         "PaperlessBilling": "No",
#         "PaymentMethod": "Credit card (automatic)",
#         "MonthlyCharges": 59.85,
#         "TotalCharges": 1436.4
#     }
    
#     try:
#         response = requests.post(
#             f"{BASE_URL}/api/v1/ai/explain",
#             json=customer_data,
#             params={"model_type": "ollama"}  # Try Ollama first
#         )
        
#         if response.status_code == 200:
#             data = response.json()
#             print("✅ AI explanation generated!")
            
#             prediction = data.get("prediction", {})
#             explanation = data.get("explanation", "")
            
#             print(f"\n📊 Prediction:")
#             print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
#             print(f"   Will Churn: {'Yes' if prediction.get('churn_label') == 1 else 'No'}")
            
#             print(f"\n📝 Explanation ({data.get('model_used', 'unknown')}):")
#             print(f"   {explanation[:200]}..." if len(explanation) > 200 else f"   {explanation}")
            
#             return True
#         else:
#             print(f"❌ Failed: {response.status_code}")
#             print(f"   Error: {response.text}")
#             return False
#     except Exception as e:
#         print(f"❌ Request failed: {e}")
#         return False

# def test_ai_recommendations():
#     """Test AI recommendations generation."""
#     print("\n🎯 Testing AI Recommendations Generation")
#     print("-" * 40)
    
#     customer_data = {
#         "gender": "Female",
#         "SeniorCitizen": 0,
#         "Partner": "Yes",
#         "Dependents": "Yes",
#         "tenure": 36,
#         "PhoneService": "Yes",
#         "InternetService": "DSL",
#         "Contract": "One year",
#         "PaperlessBilling": "No",
#         "PaymentMethod": "Bank transfer",
#         "MonthlyCharges": 55.75,
#         "TotalCharges": 2007.0
#     }
    
#     try:
#         response = requests.post(
#             f"{BASE_URL}/api/v1/ai/recommendations",
#             json=customer_data
#         )
        
#         if response.status_code == 200:
#             data = response.json()
#             print("✅ AI recommendations generated!")
            
#             prediction = data.get("prediction", {})
#             recommendations = data.get("recommendations", [])
            
#             print(f"\n📊 Customer Risk:")
#             print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
#             print(f"   Risk Level: {prediction.get('risk_level')}")
            
#             print(f"\n📋 Recommendations ({data.get('model_used', 'basic')}):")
#             for i, rec in enumerate(recommendations[:5], 1):
#                 print(f"   {i}. {rec}")
            
#             return True
#         else:
#             print(f"❌ Failed: {response.status_code}")
#             print(f"   Error: {response.text}")
#             return False
#     except Exception as e:
#         print(f"❌ Request failed: {e}")
#         return False

# def test_complete_ai_analysis():
#     """Test complete AI analysis."""
#     print("\n🔬 Testing Complete AI Analysis")
#     print("-" * 40)
    
#     customer_data = {
#         "customer_id": "CUST_FULL_001",
#         "gender": "Male",
#         "SeniorCitizen": 1,
#         "Partner": "No",
#         "Dependents": "No",
#         "tenure": 3,
#         "PhoneService": "Yes",
#         "InternetService": "Fiber optic",
#         "Contract": "Month-to-month",
#         "PaperlessBilling": "Yes",
#         "PaymentMethod": "Electronic check",
#         "MonthlyCharges": 105.25,
#         "TotalCharges": 315.75
#     }
    
#     try:
#         response = requests.post(
#             f"{BASE_URL}/api/v1/ai/complete-analysis",
#             json=customer_data
#         )
        
#         if response.status_code == 200:
#             data = response.json()
#             print("✅ Complete AI analysis successful!")
            
#             prediction = data.get("prediction", {})
            
#             print(f"\n📊 Results Summary:")
#             print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
#             print(f"   Prediction: {prediction.get('prediction')}")
#             print(f"   AI Models Available: {data.get('ai_models_available', 0)}")
#             print(f"   Model Used: {data.get('model_used', 'none')}")
            
#             recommendations = data.get("recommendations", [])
#             if recommendations:
#                 print(f"\n🎯 Top Recommendations:")
#                 for i, rec in enumerate(recommendations[:3], 1):
#                     print(f"   {i}. {rec}")
            
#             return True
#         else:
#             print(f"❌ Failed: {response.status_code}")
#             print(f"   Error: {response.text}")
#             return False
#     except Exception as e:
#         print(f"❌ Request failed: {e}")
#         return False

# def setup_ollama():
#     """Guide for setting up Ollama."""
#     print("\n🛠️  Setting up Ollama for Local AI")
#     print("-" * 40)
    
#     print("To use LLaMA 3 locally with Ollama:")
#     print("\n1. Install Ollama:")
#     print("   Visit: https://ollama.ai/download")
#     print("   Or use: curl -fsSL https://ollama.ai/install.sh | sh")
    
#     print("\n2. Pull LLaMA 3 model:")
#     print("   ollama pull llama3")
    
#     print("\n3. Start Ollama service:")
#     print("   ollama serve")
    
#     print("\n4. Update .env file:")
#     print("   OLLAMA_ENABLED=true")
#     print("   OLLAMA_BASE_URL=http://localhost:11434")
#     print("   OLLAMA_MODEL=llama3")
    
#     print("\n5. Test Ollama:")
#     print("   ollama run llama3 'Hello, how are you?'")
    
#     return False

# def interactive_menu():
#     """Interactive test menu."""
#     print("\n" + "=" * 60)
#     print("🤖 AI FEATURES TEST SUITE")
#     print("=" * 60)
    
#     # Check if server is running
#     try:
#         requests.get(f"{BASE_URL}", timeout=2)
#         print("✅ Server is running")
#     except:
#         print("❌ Server is not running!")
#         print("💡 Start with: uvicorn app.main:app --reload")
#         return
    
#     print("\nAvailable tests:")
#     print("1. 🤖 Check AI models status")
#     print("2. 💡 Test AI insights generation")
#     print("3. 📚 Test AI explanation")
#     print("4. 🎯 Test AI recommendations")
#     print("5. 🔬 Test complete AI analysis")
#     print("6. 🛠️  Setup Ollama (for local LLaMA 3)")
#     print("7. 🔄 Run all tests")
#     print("0. ↩️  Exit")
    
#     choice = input("\nEnter your choice (0-7): ")
    
#     if choice == "1":
#         test_ai_models_status()
#     elif choice == "2":
#         test_ai_insights()
#     elif choice == "3":
#         test_ai_explanation()
#     elif choice == "4":
#         test_ai_recommendations()
#     elif choice == "5":
#         test_complete_ai_analysis()
#     elif choice == "6":
#         setup_ollama()
#     elif choice == "7":
#         print("\n" + "=" * 60)
#         print("Running all AI tests...")
#         print("=" * 60)
#         test_ai_models_status()
#         test_ai_insights()
#         test_ai_explanation()
#         test_ai_recommendations()
#         test_complete_ai_analysis()
#     elif choice == "0":
#         print("Exiting...")
#         return
#     else:
#         print("Invalid choice!")
    
#     # Ask to continue
#     if choice != "0":
#         cont = input("\nRun another test? (y/n): ")
#         if cont.lower() == 'y':
#             interactive_menu()

# if __name__ == "__main__":
#     interactive_menu()












import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_ai_insights_debug():
    """Debug AI insights endpoint."""
    print("🔍 Debugging AI Insights Endpoint")
    print("=" * 60)
    
    customer_data = {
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
    
    print(f"Sending request to: {BASE_URL}/api/v1/ai/insights")
    print(f"Customer data: {json.dumps(customer_data, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/ai/insights",
            json=customer_data,
            timeout=30
        )
        
        print(f"\nResponse status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ SUCCESS!")
            print(json.dumps(data, indent=2))
            
            # Check what we got
            prediction = data.get('prediction', {})
            insights = data.get('insights', {})
            
            print(f"\n📊 Prediction Summary:")
            print(f"   Churn Probability: {prediction.get('churn_probability', 0):.1%}")
            print(f"   Prediction: {prediction.get('prediction')}")
            print(f"   SHAP values count: {len(prediction.get('shap_values', {}))}")
            
            print(f"\n🤖 AI Insights Summary:")
            basic = insights.get('basic_insights', {})
            print(f"   Risk Level: {basic.get('risk_level')}")
            print(f"   Key Factors: {basic.get('key_factors', [])}")
            
            ai_enhanced = insights.get('ai_enhanced', {})
            print(f"   AI Models used: {list(ai_enhanced.keys())}")
            
            return True
        else:
            print(f"❌ FAILED: {response.status_code}")
            print(f"Error details:")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server")
        print("💡 Make sure the server is running: uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"❌ Request failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prediction_only():
    """Test just the prediction endpoint to isolate the issue."""
    print("\n🎯 Testing Prediction Endpoint Only")
    print("-" * 40)
    
    customer_data = {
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
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/predict",
            json=customer_data,
            timeout=30
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Prediction endpoint works!")
            print(json.dumps(data, indent=2))
            return True
        else:
            print(f"❌ Prediction failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_server_status():
    """Check if server is running and endpoints are available."""
    print("🌐 Checking Server Status")
    print("-" * 40)
    
    endpoints = [
        ("/", "Root endpoint"),
        ("/api/v1/health", "Health check"),
        ("/api/v1/predict", "Prediction endpoint"),
        ("/api/v1/ai/insights", "AI insights endpoint"),
    ]
    
    for endpoint, description in endpoints:
        try:
            if endpoint == "/api/v1/predict" or endpoint == "/api/v1/ai/insights":
                # These are POST endpoints, check if they exist in docs
                resp = requests.get(f"{BASE_URL}/docs", timeout=5)
                if resp.status_code == 200:
                    print(f"✅ {description}: Exists (check /docs)")
                else:
                    print(f"❌ {description}: Not found")
            else:
                resp = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
                if resp.status_code < 400:
                    print(f"✅ {description}: OK")
                else:
                    print(f"❌ {description}: Error {resp.status_code}")
        except Exception as e:
            print(f"❌ {description}: Cannot connect - {e}")
    
    return True

def interactive_debug():
    """Interactive debug menu."""
    print("\n🔧 AI Insights Debug Menu")
    print("=" * 60)
    
    print("1. Check server status")
    print("2. Test prediction endpoint only")
    print("3. Test AI insights endpoint")
    print("4. Run all tests")
    print("0. Exit")
    
    choice = input("\nEnter choice (0-4): ")
    
    if choice == "1":
        check_server_status()
    elif choice == "2":
        test_prediction_only()
    elif choice == "3":
        test_ai_insights_debug()
    elif choice == "4":
        check_server_status()
        test_prediction_only()
        test_ai_insights_debug()
    elif choice == "0":
        return
    
    # Ask to continue
    if choice != "0":
        cont = input("\nRun another test? (y/n): ")
        if cont.lower() == 'y':
            interactive_debug()

if __name__ == "__main__":
    interactive_debug()