import requests
import json
import sys

def test_ollama_connection():
    """Test Ollama connection and models."""
    print("🔧 Testing Ollama Connection")
    print("=" * 60)
    
    base_url = "http://localhost:11434"
    
    try:
        # Test connection
        print(f"Testing connection to {base_url}...")
        response = requests.get(f"{base_url}/api/tags", timeout=10)
        
        if response.status_code == 200:
            print("✅ Ollama server is running!")
            
            models = response.json().get("models", [])
            print(f"\n📋 Available models ({len(models)}):")
            for model in models:
                name = model.get("name", "Unknown")
                size = model.get("size", 0)
                size_gb = size / (1024**3)  # Convert to GB
                print(f"   • {name} ({size_gb:.1f} GB)")
            
            # Test a simple generation
            print(f"\n🧪 Testing model generation...")
            test_response = requests.post(
                f"{base_url}/api/generate",
                json={
                    "model": "llama3" if models else "llama2",
                    "prompt": "Say hello in one word.",
                    "stream": False,
                    "options": {"num_predict": 10}
                },
                timeout=15
            )
            
            if test_response.status_code == 200:
                result = test_response.json()
                print(f"✅ Model test successful!")
                print(f"   Response: {result.get('response', 'No response')}")
                return True
            else:
                print(f"❌ Model test failed: {test_response.status_code}")
                print(f"   Error: {test_response.text[:200]}")
                return False
                
        else:
            print(f"❌ Ollama server error: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Ollama server")
        print("\n💡 To start Ollama:")
        print("   1. Install: curl -fsSL https://ollama.ai/install.sh | sh")
        print("   2. Start: ollama serve")
        print("   3. Pull model: ollama pull llama3")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_ollama_with_churn():
    """Test Ollama with churn prediction data."""
    print("\n📊 Testing Ollama with Churn Data")
    print("=" * 60)
    
    customer_data = {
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
    
    base_url = "http://localhost:11434"
    
    prompt = f"""You are a customer churn analysis expert. 

Customer Data:
{json.dumps(customer_data, indent=2)}

Churn Probability: 66.35%

Provide brief analysis:
1. Key risk factors
2. One recommendation

Response:"""
    
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt[:500],  # Limit prompt length
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 150
                }
            },
            timeout=20
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Ollama churn analysis successful!")
            print(f"\n🤖 Analysis:")
            print(result.get('response', 'No response'))
            return True
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"Error: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def interactive_test():
    """Interactive Ollama test."""
    print("\n🔄 Interactive Ollama Test")
    print("=" * 60)
    
    print("1. Test Ollama connection")
    print("2. Test with churn data")
    print("3. Run both tests")
    print("0. Exit")
    
    choice = input("\nEnter choice (0-3): ")
    
    if choice == "1":
        test_ollama_connection()
    elif choice == "2":
        test_ollama_with_churn()
    elif choice == "3":
        test_ollama_connection()
        test_ollama_with_churn()
    elif choice == "0":
        return
    
    # Ask to continue
    if choice != "0":
        cont = input("\nRun another test? (y/n): ")
        if cont.lower() == 'y':
            interactive_test()

if __name__ == "__main__":
    interactive_test()