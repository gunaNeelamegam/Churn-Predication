from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, Optional, List
from enum import Enum

from app.services.ai_plugin import AIPluginService, AIModelType
from app.services.inference_service import InferenceService
from app.core.config import settings
import pandas as pd

router = APIRouter()

# Initialize services
ai_service = AIPluginService()
inference_service = None

try:
    inference_service = InferenceService(
        model_path=settings.MODEL_PATH,
        preprocessor_path=settings.PREPROCESSOR_PATH,
        metadata_path=settings.METADATA_PATH
    )
except Exception as e:
    print(f"⚠️ Could not initialize inference service for insights: {e}")

class ModelType(str, Enum):
    """Model type for API."""
    HUGGINGFACE = "huggingface"
    OPENAI = "openai"
    OLLAMA = "ollama"
    ALL = "all"

@router.get("/ai/models/status")
async def get_ai_models_status():
    """Get status of all AI models."""
    try:
        status = ai_service.get_model_status()
        return {
            "success": True,
            "status": status,
            "message": f"Total AI models available: {len(ai_service.models)}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model status: {str(e)}")


@router.post("/ai/insights")
async def get_ai_insights(
    customer_data: Dict[str, Any],
    model_type: Optional[ModelType] = ModelType.ALL
):
    """Get AI-enhanced insights for a customer."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        print(f"📊 Getting AI insights for customer data...")
        
        # Make prediction first
        df = pd.DataFrame([customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        prediction_data = {
            "churn_label": int(label),
            "churn_probability": float(proba),
            "probability_percent": f"{proba * 100:.2f}%",
            "prediction": "likely to churn" if label == 1 else "not likely to churn",
            "shap_values": shap_values
        }
        
        print(f"✅ Prediction made: churn_prob={proba:.2%}, label={label}")
        
        # Convert API model type to internal enum
        ai_model_type = None
        if model_type != ModelType.ALL:
            try:
                ai_model_type = AIModelType(model_type.value)
            except ValueError:
                print("Error : Invalid model type provided")
                raise HTTPException(status_code=400, detail=f"Invalid model type: {model_type}")
        
        # Get AI-enhanced insights
        insights = ai_service.generate_enhanced_insights(
            prediction_data=prediction_data,
            customer_data=customer_data,
            model_type=ai_model_type
        )
        
        response = {
            "success": True,
            "prediction": prediction_data,
            "insights": insights,
            "model_used": model_type.value
        }
        
        print(f"✅ AI insights generated successfully")
        return response
        
    except Exception as e:
        print(f"❌ AI insights error: {e}")
        import traceback
        traceback.print_exc()
        
        # Return a basic response even if AI fails
        try:
            # At least return the prediction
            df = pd.DataFrame([customer_data])
            label, proba, _ = inference_service.predict_single(df)
            
            return {
                "success": False,
                "error": f"AI insights failed: {str(e)}",
                "prediction": {
                    "churn_label": int(label),
                    "churn_probability": float(proba),
                    "probability_percent": f"{proba * 100:.2f}%",
                    "prediction": "likely to churn" if label == 1 else "not likely to churn",
                },
                "note": "Basic prediction successful, but AI insights failed"
            }
        except Exception as inner_e:
            raise HTTPException(status_code=400, detail=f"Failed completely: {str(inner_e)}")

@router.post("/ai/explain")
async def explain_prediction(
    customer_data: Dict[str, Any],
    model_type: Optional[ModelType] = ModelType.OLLAMA
):
    """Get AI explanation for a prediction."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        prediction_data = {
            "churn_label": int(label),
            "churn_probability": float(proba),
            "shap_values": shap_values
        }
        
        # Get explanation from specific model
        ai_model_type = AIModelType(model_type.value) if model_type != ModelType.ALL else None
        
        if ai_model_type and ai_model_type in ai_service.models:
            model = ai_service.models[ai_model_type]
            if model.is_available():
                explanation = model.explain_prediction(prediction_data, shap_values)
                
                return {
                    "success": True,
                    "prediction": {
                        "churn_probability": proba,
                        "churn_label": label,
                        "prediction": "likely to churn" if label == 1 else "not likely to churn"
                    },
                    "explanation": explanation,
                    "model_used": model_type.value
                }
        
        # Fallback: Use any available model
        for mt, model in ai_service.models.items():
            if model.is_available():
                explanation = model.explain_prediction(prediction_data, shap_values)
                return {
                    "success": True,
                    "prediction": {
                        "churn_probability": proba,
                        "churn_label": label,
                        "prediction": "likely to churn" if label == 1 else "not likely to churn"
                    },
                    "explanation": explanation,
                    "model_used": mt.value
                }
        
        # No AI models available
        return {
            "success": True,
            "prediction": {
                "churn_probability": proba,
                "churn_label": label,
                "prediction": "likely to churn" if label == 1 else "not likely to churn"
            },
            "explanation": "AI explanation not available. Please check AI model configuration.",
            "model_used": "none"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to generate explanation: {str(e)}")

@router.post("/ai/recommendations")
async def get_ai_recommendations(
    customer_data: Dict[str, Any],
    model_type: Optional[ModelType] = ModelType.ALL
):
    """Get AI-generated business recommendations."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([customer_data])
        label, proba, _ = inference_service.predict_single(df)
        
        prediction_data = {
            "churn_label": int(label),
            "churn_probability": float(proba)
        }
        
        # Get recommendations
        ai_model_type = AIModelType(model_type.value) if model_type != ModelType.ALL else None
        
        if ai_model_type and ai_model_type in ai_service.models:
            model = ai_service.models[ai_model_type]
            if model.is_available():
                recommendations = model.generate_recommendations(prediction_data, customer_data)
                
                return {
                    "success": True,
                    "prediction": {
                        "churn_probability": proba,
                        "churn_label": label,
                        "risk_level": "HIGH" if proba > 0.7 else "MEDIUM" if proba > 0.4 else "LOW"
                    },
                    "recommendations": recommendations,
                    "model_used": model_type.value
                }
        
        # Fallback: Use any available model
        all_recommendations = []
        models_used = []
        
        for mt, model in ai_service.models.items():
            if model.is_available():
                recommendations = model.generate_recommendations(prediction_data, customer_data)
                all_recommendations.extend(recommendations)
                models_used.append(mt.value)
        
        if all_recommendations:
            # Remove duplicates and limit to top 10
            unique_recommendations = []
            seen = set()
            for rec in all_recommendations:
                if rec not in seen:
                    seen.add(rec)
                    unique_recommendations.append(rec)
            
            return {
                "success": True,
                "prediction": {
                    "churn_probability": proba,
                    "churn_label": label,
                    "risk_level": "HIGH" if proba > 0.7 else "MEDIUM" if proba > 0.4 else "LOW"
                },
                "recommendations": unique_recommendations[:10],
                "models_used": models_used
            }
        
        # No AI models available - fallback to basic recommendations
        basic_recs = []
        if proba > 0.7:
            basic_recs = [
                "Immediate intervention required",
                "Contact customer within 24 hours",
                "Offer retention discount",
                "Schedule account review"
            ]
        elif proba > 0.4:
            basic_recs = [
                "Monitor customer engagement",
                "Send satisfaction survey",
                "Consider loyalty program enrollment"
            ]
        else:
            basic_recs = [
                "Maintain current service level",
                "Include in regular communications",
                "Monitor for any service issues"
            ]
        
        return {
            "success": True,
            "prediction": {
                "churn_probability": proba,
                "churn_label": label,
                "risk_level": "HIGH" if proba > 0.7 else "MEDIUM" if proba > 0.4 else "LOW"
            },
            "recommendations": basic_recs,
            "model_used": "basic",
            "note": "Using basic recommendations as AI models are not available"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to generate recommendations: {str(e)}")

@router.post("/ai/complete-analysis")
async def get_complete_ai_analysis(
    customer_data: Dict[str, Any],
    background_tasks: BackgroundTasks = None
):
    """Get complete AI analysis (prediction + insights + recommendations)."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        prediction_data = {
            "churn_label": int(label),
            "churn_probability": float(proba),
            "probability_percent": f"{proba * 100:.2f}%",
            "prediction": "likely to churn" if label == 1 else "not likely to churn",
            "shap_values": shap_values
        }
        
        # Get AI insights from all available models
        insights = ai_service.generate_enhanced_insights(prediction_data, customer_data)
        
        # Get recommendations from first available model
        recommendations = []
        model_used = "none"
        
        for model_type, model in ai_service.models.items():
            if model.is_available():
                recommendations = model.generate_recommendations(prediction_data, customer_data)
                model_used = model_type.value
                break
        
        if not recommendations:
            # Fallback to basic recommendations
            if proba > 0.7:
                recommendations = ["Immediate intervention required", "Offer retention discount"]
            elif proba > 0.4:
                recommendations = ["Monitor engagement", "Send satisfaction survey"]
            else:
                recommendations = ["Maintain service level", "Regular communications"]
        
        return {
            "success": True,
            "prediction": prediction_data,
            "insights": insights,
            "recommendations": recommendations,
            "model_used": model_used,
            "ai_models_available": len(ai_service.models)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to complete analysis: {str(e)}")
