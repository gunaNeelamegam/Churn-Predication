import requests
import json

def test_small_model():
    """Test with smaller model to avoid memory issues."""
    print("🧠 Testing with Memory-Optimized Setup")
    print("=" * 60)
    
    base_url = "http://localhost:11434"
    
    # First, check available models
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        models = response.json().get("models", [])
        
        print("📋 Available models:")
        for model in models:
            name = model.get("name", "Unknown")
            size_gb = model.get("size", 0) / (1024**3)
            print(f"   • {name} ({size_gb:.1f} GB)")
        
        # Find the smallest model
        smallest_model = None
        smallest_size = float('inf')
        
        for model in models:
            name = model.get("name", "")
            size = model.get("size", float('inf'))
            
            # Prefer llama3.2 or similar small models
            if "3.2" in name or "grocery" in name:
                smallest_model = name
                break
                
            if size < smallest_size:
                smallest_model = name
                smallest_size = size
        
        if not smallest_model:
            print("❌ No models available")
            return False
        
        print(f"\n🎯 Selected model: {smallest_model}")
        
        # Test with very simple prompt
        test_prompt = "Say OK if working."
        
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": smallest_model,
                "prompt": test_prompt,
                "stream": False,
                "options": {
                    "num_predict": 10,  # Very short
                    "num_thread": 2,    # Few threads
                }
            },
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Model test successful!")
            print(f"   Response: {result.get('response', 'No response')}")
            return True
        elif response.status_code == 500:
            error = response.json().get("error", "")
            print(f"❌ Model error: {error}")
            
            if "memory" in error.lower():
                print("\n💡 Memory solutions:")
                print("1. Pull smaller model: ollama pull llama3.2")
                print("2. Close other applications to free RAM")
                print("3. Add swap space: sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile")
                print("4. Use CPU-only: export OLLAMA_NUM_GPU=0")
            
            return False
        else:
            print(f"❌ Failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def setup_optimized_ollama():
    """Guide for setting up memory-optimized Ollama."""
    print("\n⚙️  Memory-Optimized Ollama Setup")
    print("=" * 60)
    
    print("Your system has 3.1GB RAM available. Recommended setup:")
    
    print("\n1. **Stop Ollama if running:**")
    print("   pkill ollama")
    
    print("\n2. **Pull smaller models:**")
    print("   ollama pull llama3.2:latest    # 1.9GB (recommended)")
    print("   ollama pull mistral:7b         # 4.1GB (if you have swap)")
    print("   ollama pull gemma:2b           # 1.6GB (very small)")
    
    print("\n3. **Start Ollama with memory limits:**")
    print("   OLLAMA_NUM_GPU=0 OLLAMA_MAX_LOADED_MODELS=1 ollama serve")
    
    print("\n4. **Create swap space (if needed):**")
    print("   sudo fallocate -l 4G /swapfile")
    print("   sudo chmod 600 /swapfile")
    print("   sudo mkswap /swapfile")
    print("   sudo swapon /swapfile")
    print("   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab")
    
    print("\n5. **Test with small model:**")
    print("   ollama run llama3.2 'Hello'")
    
    return True

def check_system_memory():
    """Check system memory."""
    import psutil
    
    print("\n💻 System Memory Check")
    print("=" * 60)
    
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    print(f"Total RAM: {mem.total / (1024**3):.1f} GB")
    print(f"Available RAM: {mem.available / (1024**3):.1f} GB")
    print(f"Used RAM: {mem.used / (1024**3):.1f} GB")
    print(f"RAM Usage: {mem.percent}%")
    
    print(f"\nTotal Swap: {swap.total / (1024**3):.1f} GB")
    print(f"Used Swap: {swap.used / (1024**3):.1f} GB")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    if mem.available < 2 * 1024**3:  # Less than 2GB
        print("• Pull smaller model: ollama pull llama3.2")
        print("• Close unused applications")
        print("• Add swap space")
    else:
        print("• You should be able to run llama3.2 (1.9GB)")
    
    return mem.available

if __name__ == "__main__":
    print("🧠 Memory-Optimized Ollama Setup")
    print("=" * 60)
    
    # Check memory
    try:
        import psutil
        available_memory = check_system_memory()
        
        if available_memory < 1.5 * 1024**3:  # Less than 1.5GB
            print("\n⚠️  WARNING: Very low memory available!")
            setup_optimized_ollama()
        else:
            print("\n✅ Enough memory available for small models")
            test_small_model()
            
    except ImportError:
        print("Install psutil: pip install psutil")
        test_small_model()