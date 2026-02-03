from typing import Dict, Any, Optional, List
from enum import Enum
import json
import os
from abc import ABC, abstractmethod

class AIModelType(Enum):
    """Supported AI model types."""
    HUGGINGFACE = "huggingface"
    OPENAI = "openai"
    OLLAMA = "ollama"
    CLAUDE = "claude"
    GEMINI = "gemini"

class AIModelConfig:
    """Configuration for AI models."""
    
    def __init__(self):
        self.configs = {
            AIModelType.HUGGINGFACE: {
                "enabled": os.getenv("HF_ENABLED", "false").lower() == "true",
                "model_name": os.getenv("HF_MODEL", "microsoft/DialoGPT-small"),
                "api_token": os.getenv("HF_TOKEN"),
                "max_length": int(os.getenv("HF_MAX_LENGTH", "150")),
                "temperature": float(os.getenv("HF_TEMPERATURE", "0.7"))
            },
            AIModelType.OPENAI: {
                "enabled": os.getenv("OPENAI_ENABLED", "false").lower() == "true",
                "api_key": os.getenv("OPENAI_API_KEY"),
                "model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                "max_tokens": int(os.getenv("OPENAI_MAX_TOKENS", "500")),
                "temperature": float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
            },
            AIModelType.OLLAMA: {
                "enabled": os.getenv("OLLAMA_ENABLED", "false").lower() == "true",
                "base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                "model": os.getenv("OLLAMA_MODEL", "llama3"),
                "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))
            }
        }
    
    def get_config(self, model_type: AIModelType) -> Dict[str, Any]:
        """Get configuration for a specific model type."""
        return self.configs.get(model_type, {})
    
    def is_enabled(self, model_type: AIModelType) -> bool:
        """Check if a model type is enabled."""
        config = self.get_config(model_type)
        return config.get("enabled", False)

class BaseAIModel(ABC):
    """Base class for AI models."""
    
    @abstractmethod
    def generate_insights(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Generate insights based on prediction and customer data."""
        pass
    
    @abstractmethod
    def explain_prediction(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Explain the prediction in natural language."""
        pass
    
    @abstractmethod
    def generate_recommendations(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> List[str]:
        """Generate business recommendations."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the model is available."""
        pass

class HuggingFaceModel(BaseAIModel):
    """Hugging Face model implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """Load the Hugging Face model."""
        try:
            from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
            
            model_name = self.config.get("model_name", "microsoft/DialoGPT-small")
            
            # Use pipeline for text generation
            self.generator = pipeline(
                "text-generation",
                model=model_name,
                tokenizer=model_name,
                max_length=self.config.get("max_length", 150),
                temperature=self.config.get("temperature", 0.7)
            )
            self.available = True
        except Exception as e:
            print(f"⚠️ Failed to load Hugging Face model: {e}")
            self.available = False
    
    def generate_insights(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Generate insights using Hugging Face model with timeout."""
        if not self.available:
            return "Hugging Face model not available."
        
        # Add timeout protection
        import signal
        from contextlib import contextmanager
        
        @contextmanager
        def timeout(seconds):
            def signal_handler(signum, frame):
                raise TimeoutError("Generation timed out")
            
            signal.signal(signal.SIGALRM, signal_handler)
            signal.alarm(seconds)
            try:
                yield
            finally:
                signal.alarm(0)
        
        prompt = self._create_insights_prompt(prediction_data, customer_data)
        
        try:
            with timeout(10):  # 10 second timeout
                result = self.generator(
                    prompt,
                    max_length=self.config.get("max_length", 100),  # Shorter for speed
                    num_return_sequences=1,
                    temperature=self.config.get("temperature", 0.7)
                )
                return result[0]['generated_text'].replace(prompt, "").strip()
        except TimeoutError:
            return "Hugging Face generation timed out."
        except Exception as e:
            return f"Error generating insights: {str(e)[:100]}"
        
    def explain_prediction(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Explain prediction using Hugging Face model."""
        if not self.available:
            return "Hugging Face model not available."
        
        prompt = self._create_explanation_prompt(prediction_data, shap_values)
        
        try:
            result = self.generator(
                prompt,
                max_length=self.config.get("max_length", 200),
                num_return_sequences=1,
                temperature=self.config.get("temperature", 0.7)
            )
            return result[0]['generated_text'].replace(prompt, "").strip()
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    def generate_recommendations(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations using Hugging Face model."""
        if not self.available:
            return ["Hugging Face model not available."]
        
        prompt = self._create_recommendations_prompt(prediction_data, customer_data)
        
        try:
            result = self.generator(
                prompt,
                max_length=self.config.get("max_length", 250),
                num_return_sequences=1,
                temperature=self.config.get("temperature", 0.7)
            )
            text = result[0]['generated_text'].replace(prompt, "").strip()
            # Parse recommendations from text
            return [rec.strip() for rec in text.split("\n") if rec.strip()]
        except Exception as e:
            return [f"Error generating recommendations: {str(e)}"]
    
    def _create_insights_prompt(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Create prompt for insights generation."""
        churn_prob = prediction_data.get('churn_probability', 0)
        prediction = prediction_data.get('prediction', 'Unknown')
        
        prompt = f"""Analyze this customer churn prediction:

Customer Data:
{json.dumps(customer_data, indent=2)}

Prediction:
- Churn Probability: {churn_prob:.1%}
- Prediction: {prediction}

Provide insights about why this customer might churn based on their data. Focus on key factors and patterns.

Insights:"""
        return prompt
    
    def _create_explanation_prompt(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Create prompt for explanation generation."""
        churn_prob = prediction_data.get('churn_probability', 0)
        
        # Get top 5 features by absolute SHAP value
        top_features = sorted(
            shap_values.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:5]
        
        prompt = f"""Explain this churn prediction in simple terms:

Churn Probability: {churn_prob:.1%}

Feature Importance (Top 5):
"""
        for feature, value in top_features:
            direction = "increases" if value > 0 else "decreases"
            prompt += f"- {feature}: {abs(value):.3f} ({direction} churn risk)\n"
        
        prompt += "\nExplain what these features mean for churn prediction in business terms:"
        return prompt
    
    def _create_recommendations_prompt(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Create prompt for recommendations generation."""
        churn_prob = prediction_data.get('churn_probability', 0)
        churn_label = prediction_data.get('churn_label', 0)
        
        prompt = f"""Generate business recommendations for customer retention:

Customer Profile:
{json.dumps(customer_data, indent=2)}

Churn Risk: {churn_prob:.1%} ({'High Risk' if churn_label == 1 else 'Low Risk'})

Provide 5 specific, actionable recommendations to retain this customer. Focus on:
1. Immediate actions for high-risk customers
2. Contract and pricing strategies
3. Service improvements
4. Engagement tactics
5. Long-term retention

Recommendations:"""
        return prompt
    
    def is_available(self) -> bool:
        return self.available

class OpenAIModel(BaseAIModel):
    """OpenAI GPT model implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client."""
        try:
            import openai
            openai.api_key = self.config.get("api_key")
            self.client = openai.OpenAI(api_key=self.config.get("api_key"))
            self.available = True
        except Exception as e:
            print(f"⚠️ Failed to initialize OpenAI: {e}")
            self.available = False
    
    def generate_insights(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Generate insights using OpenAI GPT."""
        if not self.available:
            return "OpenAI model not available."
        
        prompt = self._create_insights_prompt(prediction_data, customer_data)
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=[
                    {"role": "system", "content": "You are a customer churn analysis expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.get("max_tokens", 500),
                temperature=self.config.get("temperature", 0.7)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating insights: {str(e)}"
    
    def explain_prediction(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Explain prediction using OpenAI GPT."""
        if not self.available:
            return "OpenAI model not available."
        
        prompt = self._create_explanation_prompt(prediction_data, shap_values)
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=[
                    {"role": "system", "content": "Explain machine learning predictions in simple business terms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.get("max_tokens", 300),
                temperature=self.config.get("temperature", 0.7)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    def generate_recommendations(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations using OpenAI GPT."""
        if not self.available:
            return ["OpenAI model not available."]
        
        prompt = self._create_recommendations_prompt(prediction_data, customer_data)
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=[
                    {"role": "system", "content": "Provide specific, actionable business recommendations for customer retention."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.get("max_tokens", 600),
                temperature=self.config.get("temperature", 0.7)
            )
            text = response.choices[0].message.content.strip()
            # Parse numbered or bulleted recommendations
            import re
            recommendations = re.split(r'\n\d+\.|\n-|\n•|\n\*', text)
            return [rec.strip() for rec in recommendations if rec.strip()][:5]
        except Exception as e:
            return [f"Error generating recommendations: {str(e)}"]
    
    def _create_insights_prompt(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Create prompt for insights generation."""
        return self._create_prompt("insights", prediction_data, customer_data)
    
    def _create_explanation_prompt(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Create prompt for explanation generation."""
        return self._create_prompt("explanation", prediction_data, {"shap_values": shap_values})
    
    def _create_recommendations_prompt(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Create prompt for recommendations generation."""
        return self._create_prompt("recommendations", prediction_data, customer_data)
    
    def _create_prompt(self, task: str, prediction_data: Dict[str, Any], additional_data: Dict[str, Any]) -> str:
        """Create generic prompt for different tasks."""
        churn_prob = prediction_data.get('churn_probability', 0)
        churn_label = prediction_data.get('churn_label', 0)
        
        prompt = f"""
        Task: Generate {task} for customer churn prediction
        
        Prediction Details:
        - Churn Probability: {churn_prob:.1%}
        - Risk Level: {'HIGH' if churn_prob > 0.7 else 'MEDIUM' if churn_prob > 0.4 else 'LOW'}
        - Predicted to Churn: {'YES' if churn_label == 1 else 'NO'}
        
        Additional Data:
        {json.dumps(additional_data, indent=2)}
        
        Please provide {task} based on this information.
        """
        return prompt
    
    def is_available(self) -> bool:
        return self.available

class OllamaModel(BaseAIModel):
    """Ollama (local LLM) implementation with memory optimization."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.available = False
        self.model_loaded = False
        self._check_availability()
    
    def _check_availability(self):
        """Check if Ollama is available and find a suitable model."""
        try:
            import requests
            base_url = self.config.get("base_url", "http://localhost:11434")
            
            # First check if Ollama is running
            response = requests.get(f"{base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                self.available = True
                print(f"✅ Ollama server is available at {base_url}")
                
                # Get available models
                models = response.json().get("models", [])
                available_model_names = [m.get("name", "") for m in models]
                print(f"📋 Available models: {available_model_names}")
                
                # Try to find a model that fits in memory
                # Order of preference (smallest to largest)
                preferred_models = [
                    "llama3.2:latest",      # 1.9GB
                    "llama3.2",             # 1.9GB
                    "grocery_bot:latest",   # 1.9GB (custom)
                    "mistral:7b",           # 4.1GB
                    "llama3:latest",        # 4.7GB (too big for 3.1GB RAM)
                    "llama3",               # 4.7GB
                ]
                
                # Find the first available model that's likely to fit
                selected_model = None
                for model_name in preferred_models:
                    # Check if model is available
                    for available_model in available_model_names:
                        if model_name in available_model:
                            selected_model = available_model
                            break
                    
                    if selected_model:
                        # Check if it's a reasonable size for available memory
                        if "3.2" in selected_model or "grocery" in selected_model:
                            print(f"✅ Selected small model: {selected_model}")
                            self.config["model"] = "grocery_bot:latest"
                            self.model_loaded = True
                            return
                
                # If no small model found, use whatever is available
                if available_model_names:
                    selected_model = available_model_names[0]
                    print(f"⚠️  Using available model (may be large): {selected_model}")
                    print(f"💡 Consider pulling a smaller model: ollama pull llama3.2")
                    self.config["model"] = selected_model
                    self.model_loaded = True
                else:
                    print("❌ No models available. Pull a model: ollama pull llama3.2")
                    
            else:
                print(f"⚠️  Ollama responded with status {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to Ollama at {self.config.get('base_url')}")
            print(f"💡 Make sure Ollama is running: ollama serve")
        except Exception as e:
            print(f"⚠️  Ollama check failed: {e}")
    
    def _generate_with_ollama(self, prompt: str) -> str:
        """Generate text using Ollama API with memory optimization."""
        if not self.available or not self.model_loaded:
            return "Ollama not available or model not loaded"
        
        try:
            import requests
            import json
            
            base_url = self.config.get("base_url", "http://localhost:11434")
            model = self.config.get("model", "grocery_bot:latest")
            print(self.config)
            
            # Create a very simple prompt to minimize memory usage
            simplified_prompt = self._create_memory_efficient_prompt(prompt)
            
            print(f"📤 Sending to Ollama model: {model}")
            print(f"📝 Prompt length: {len(simplified_prompt)} chars")
            
            # Optimize request for low memory
            request_data = {
                "model": model,
                "prompt": simplified_prompt,
                "stream": False,
                "options": {
                    "temperature": self.config.get("temperature", 0.7),
                    "num_predict": 80,  # Very short responses
                    "top_k": 20,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_thread": self.config.get("num_thread", 2),  # Fewer threads
                    "num_gpu": self.config.get("num_gpu", 0),  # Force CPU if needed
                }
            }
            
            response = requests.post(
                f"{base_url}/api/generate",
                json=request_data,
                timeout=self.config.get("timeout", 20)
            )
            
            print(f"📥 Ollama response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "").strip()
                print("Ollama response : " , response_text)
                if response_text:
                    print(f"✅ Ollama response received ({len(response_text)} chars)")
                    # Truncate if too long
                    return response_text
                else:
                    return "Ollama returned empty response"
                    
            elif response.status_code == 500:
                error_text = response.text.lower()
                if "memory" in error_text or "ram" in error_text:
                    return "Model too large for available memory. Try: ollama pull llama3.2"
                else:
                    return f"Ollama internal error. Try a simpler model."
                    
            elif response.status_code == 404:
                return f"Model '{model}' not found. Try: ollama pull llama3.2"
                
            else:
                return f"Ollama error {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Ollama request timed out"
        except requests.exceptions.ConnectionError:
            return "Cannot connect to Ollama. Make sure 'ollama serve' is running"
        except Exception as e:
            return f"Ollama error: {str(e)[:80]}"
    
    def _create_memory_efficient_prompt(self, original_prompt: str) -> str:
        """Create a very simple prompt to minimize memory usage."""
        # Extract only the most essential information
        lines = original_prompt.split('\n')
        
        # Look for key information
        churn_prob = "unknown"
        contract_type = "unknown"
        tenure = "unknown"
        
        for line in lines:
            line_lower = line.lower()
            if "churn probability" in line_lower:
                # Extract percentage
                import re
                match = re.search(r'(\d+\.?\d*)%', line)
                if match:
                    churn_prob = match.group(1) + "%"
            elif "contract" in line_lower:
                contract_type = line.split(':')[-1].strip() if ':' in line else line
            elif "tenure" in line_lower:
                tenure = line.split(':')[-1].strip() if ':' in line else line
        
        # Create minimal prompt
        minimal_prompt = f"""Brief churn analysis:
Risk: {churn_prob}
Contract: {contract_type}
Tenure: {tenure}

Provide 1-2 sentence analysis and one recommendation."""

        return minimal_prompt[:300]  # Very short prompt
    
    def generate_insights(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> str:
        """Generate insights using Ollama."""
        # Extract only essential info
        essential_info = {
            "churn_prob": f"{prediction_data.get('churn_probability', 0):.1%}",
            "contract": customer_data.get('Contract', 'Unknown'),
            "tenure": f"{customer_data.get('tenure', 0)} months",
            "monthly_charges": f"${customer_data.get('MonthlyCharges', 0):.2f}"
        }
        
        prompt = f"Churn analysis: {json.dumps(essential_info)}"
        return self._generate_with_ollama(prompt)
    
    def explain_prediction(self, prediction_data: Dict[str, Any], shap_values: Dict[str, float]) -> str:
        """Explain prediction using Ollama."""
        # Very simple explanation request
        prompt = f"Explain {prediction_data.get('churn_probability', 0):.1%} churn risk in one sentence."
        return self._generate_with_ollama(prompt)
    
    def generate_recommendations(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations using Ollama."""
        # Simple recommendation request
        prompt = f"Suggest one way to reduce {prediction_data.get('churn_probability', 0):.1%} churn risk."
        response = self._generate_with_ollama(prompt)
        
        # Return as a list with one item
        return [response] if response else ["Monitor customer satisfaction"]
    
    def is_available(self) -> bool:
        return self.available and self.model_loaded

import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
import time

class AIPluginService:
    """Main AI plugin service that manages multiple AI models."""
    
    def __init__(self):
        self.config = AIModelConfig()
        self.models = {}
        self.executor = ThreadPoolExecutor(max_workers=3)  # Thread pool for AI calls
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all available AI models."""
        print(f"🔧 Initializing AI models...")
        
        # Check if any AI models are enabled in config
        enabled_models = []
        for model_type in AIModelType:
            if self.config.is_enabled(model_type):
                enabled_models.append(model_type.value)
        
        if not enabled_models:
            print("⚠️  No AI models enabled in .env file")
            print("💡 To enable AI models, add to .env:")
            print("   OLLAMA_ENABLED=true  # For local LLaMA (recommended)")
            print("   or OPENAI_ENABLED=true  # For GPT (requires API key)")
            print("   or HF_ENABLED=true  # For Hugging Face (requires token)")
            return
        
        print(f"📋 Enabled models: {', '.join(enabled_models)}")
        
        # Initialize models with proper error handling
        initialized_count = 0
        
        # Hugging Face
        if self.config.is_enabled(AIModelType.HUGGINGFACE):
            try:
                hf_config = self.config.get_config(AIModelType.HUGGINGFACE)
                if not hf_config.get("api_token"):
                    print("⚠️  Hugging Face: API token not set, skipping")
                else:
                    # Use a timeout for Hugging Face initialization
                    future = self.executor.submit(
                        lambda: HuggingFaceModel(hf_config)
                    )
                    try:
                        self.models[AIModelType.HUGGINGFACE] = future.result(timeout=30)
                        if self.models[AIModelType.HUGGINGFACE].is_available():
                            print(f"✅ Hugging Face model initialized")
                            initialized_count += 1
                        else:
                            del self.models[AIModelType.HUGGINGFACE]
                    except FutureTimeoutError:
                        print("❌ Hugging Face: Initialization timed out (30s)")
                    except Exception as e:
                        print(f"❌ Hugging Face: Initialization failed: {e}")
            except Exception as e:
                print(f"❌ Hugging Face: Configuration error: {e}")
        
        # OpenAI
        if self.config.is_enabled(AIModelType.OPENAI):
            try:
                openai_config = self.config.get_config(AIModelType.OPENAI)
                if not openai_config.get("api_key"):
                    print("⚠️  OpenAI: API key not set, skipping")
                else:
                    self.models[AIModelType.OPENAI] = OpenAIModel(openai_config)
                    if self.models[AIModelType.OPENAI].is_available():
                        print(f"✅ OpenAI model initialized")
                        initialized_count += 1
                    else:
                        del self.models[AIModelType.OPENAI]
            except Exception as e:
                print(f"❌ OpenAI: Initialization failed: {e}")
        
        # Ollama
        if self.config.is_enabled(AIModelType.OLLAMA):
            try:
                ollama_config = self.config.get_config(AIModelType.OLLAMA)
                # Ollama initialization is fast, no need for timeout
                self.models[AIModelType.OLLAMA] = OllamaModel(ollama_config)
                if self.models[AIModelType.OLLAMA].is_available():
                    print(f"✅ Ollama model initialized and available")
                    initialized_count += 1
                else:
                    print(f"⚠️  Ollama: Configured but not available (is Ollama running?)")
                    del self.models[AIModelType.OLLAMA]
            except Exception as e:
                print(f"❌ Ollama: Initialization failed: {e}")
        
        print(f"📊 AI models successfully initialized: {initialized_count}/{len(enabled_models)}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available model names."""
        return [model_type.value for model_type in self.models.keys()]
    
    def generate_enhanced_insights(
        self, 
        prediction_data: Dict[str, Any], 
        customer_data: Dict[str, Any],
        model_type: Optional[AIModelType] = None
    ) -> Dict[str, Any]:
        """Generate enhanced insights using AI models with timeout protection."""
        insights = {
            "basic_insights": self._generate_basic_insights(prediction_data, customer_data),
            "ai_enhanced": {},
            "available_models": self.get_available_models()
        }
        
        # If no AI models are available, return basic insights only
        if not self.models:
            print("⚠️  No AI models available, returning basic insights only")
            return insights
        
        start_time = time.time()
        
        try:
            # Use specific model if requested
            if model_type and model_type in self.models:
                model_insights = self._get_model_insights_safe(
                    model_type, 
                    self.models[model_type], 
                    prediction_data, 
                    customer_data
                )
                if model_insights:
                    insights["ai_enhanced"][model_type.value] = model_insights
            else:
                # Try all available models, but with individual timeouts
                for mt, model in self.models.items():
                    if time.time() - start_time > 25:  # Overall timeout of 25 seconds
                        print(f"⚠️  Overall AI timeout reached, stopping further model calls")
                        break
                    
                    model_insights = self._get_model_insights_safe(
                        mt, model, prediction_data, customer_data, timeout=8
                    )
                    if model_insights:
                        insights["ai_enhanced"][mt.value] = model_insights
            
            elapsed = time.time() - start_time
            print(f"⏱️  AI insights generation took {elapsed:.1f} seconds")
            
        except Exception as e:
            print(f"⚠️  Error in AI insights generation: {e}")
            # Continue with basic insights even if AI fails
        
        return insights
    
    def _get_model_insights_safe(
        self, 
        model_type: AIModelType, 
        model: BaseAIModel,
        prediction_data: Dict[str, Any], 
        customer_data: Dict[str, Any],
        timeout: int = 8
    ) -> Optional[Dict[str, Any]]:
        """Safely get insights from a model with timeout protection."""
        if not model.is_available():
            print(f"⚠️  {model_type.value}: Model not available")
            return None
        
        try:
            print(f"🤖 Generating insights with {model_type.value}...")
            print("DEBUG : " , prediction_data, customer_data)
            # Use thread pool executor with timeout
            future = self.executor.submit(
                self._call_model_methods,
                model,
                prediction_data,
                customer_data
            )
            
            result = future.result(timeout=timeout)
            print("RESULT : " , result)
            # Check if results are meaningful
            if self._has_meaningful_content(result):
                print(f"✅ {model_type.value}: Insights generated successfully")
                return result
            else:
                print(f"⚠️  {model_type.value}: Generated empty or invalid content")
                return None
                
        except FutureTimeoutError:
            print(f"⚠️  {model_type.value}: Timed out after {timeout} seconds")
            return None
        except Exception as e:
            print(f"⚠️  {model_type.value}: Error: {e}")
            return None
    
    def _call_model_methods(
        self,
        model: BaseAIModel,
        prediction_data: Dict[str, Any],
        customer_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Call all model methods."""
        return {
            "insights": model.generate_insights(prediction_data, customer_data),
            "explanation": model.explain_prediction(
                prediction_data, 
                prediction_data.get('shap_values', {})
            ),
            "recommendations": model.generate_recommendations(prediction_data, customer_data)
        }
    
    def _has_meaningful_content(self, result: Dict[str, Any]) -> bool:
        """Check if AI generated meaningful content."""
        if not result:
            return False
        
        for key, value in result.items():
            if isinstance(value, str):
                if len(value.strip()) < 10:  # Too short
                    return False
                if any(phrase in value.lower() for phrase in [
                    "not available", "error", "failed", "timed out", "not working"
                ]):
                    return False
            elif isinstance(value, list):
                if not value:
                    return False
                if len(value) == 1 and len(str(value[0])) < 10:
                    return False
        
        return True
    
    def _generate_basic_insights(self, prediction_data: Dict[str, Any], customer_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate basic insights without AI."""
        churn_prob = prediction_data.get('churn_probability', 0)
        churn_label = prediction_data.get('churn_label', 0)
        
        insights = {
            "risk_level": "HIGH" if churn_prob > 0.7 else "MEDIUM" if churn_prob > 0.4 else "LOW",
            "probability": churn_prob,
            "prediction": "Will churn" if churn_label == 1 else "Will not churn",
            "key_factors": []
        }
        
        # Analyze key factors from customer data
        if customer_data.get('Contract') == 'Month-to-month':
            insights["key_factors"].append("Month-to-month contract (higher churn risk)")
        if customer_data.get('InternetService') == 'Fiber optic':
            insights["key_factors"].append("Fiber optic service (varies by market)")
        if float(customer_data.get('tenure', 0)) < 12:
            insights["key_factors"].append("New customer (< 1 year)")
        
        return insights
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get status of all AI models."""
        status = {}
        for model_type, model in self.models.items():
            status[model_type.value] = {
                "available": model.is_available(),
                "type": model_type.value,
                "initialized": True
            }
        
        # Add configuration status
        status["configuration"] = {
            "huggingface_enabled": self.config.is_enabled(AIModelType.HUGGINGFACE),
            "openai_enabled": self.config.is_enabled(AIModelType.OPENAI),
            "ollama_enabled": self.config.is_enabled(AIModelType.OLLAMA),
            "total_initialized": len(self.models),
            "all_models": [mt.value for mt in AIModelType]
        }
        
        return status
    
    def cleanup(self):
        """Clean up resources."""
        self.executor.shutdown(wait=False)