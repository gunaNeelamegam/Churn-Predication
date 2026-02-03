from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import pandas as pd

from app.services.inference_service import InferenceService
from app.core.config import settings

router = APIRouter()

# Initialize inference service
inference_service = None
try:
    inference_service = InferenceService(
        model_path=settings.MODEL_PATH,
        preprocessor_path=settings.PREPROCESSOR_PATH,
        metadata_path=settings.METADATA_PATH
    )
except Exception as e:
    print(f"Warning: Could not initialize inference service: {e}")

@router.post("/simple/insights")
async def get_simple_insights(customer_data: Dict[str, Any]):
    """Get insights without AI - fast and reliable."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        # Generate basic insights
        churn_prob = float(proba)
        churn_label = int(label)
        
        risk_level = "HIGH" if churn_prob > 0.7 else "MEDIUM" if churn_prob > 0.4 else "LOW"
        
        # Top 5 features from SHAP
        top_features = []
        if shap_values:
            sorted_features = sorted(
                shap_values.items(),
                key=lambda x: abs(x[1]),
                reverse=True
            )[:5]
            top_features = [
                f"{feature}: {'+' if value > 0 else '-'}{abs(value):.3f}"
                for feature, value in sorted_features
            ]
        
        # Basic recommendations
        recommendations = []
        if churn_prob > 0.7:
            recommendations = [
                "Immediate intervention required",
                "Contact customer within 24 hours",
                "Offer retention discount",
                "Schedule account review"
            ]
        elif churn_prob > 0.4:
            recommendations = [
                "Monitor customer engagement",
                "Send satisfaction survey",
                "Consider loyalty program"
            ]
        else:
            recommendations = [
                "Maintain current service level",
                "Regular communications",
                "Monitor for service issues"
            ]
        
        # Contract-specific advice
        contract = customer_data.get('Contract', '').lower()
        if 'month' in contract:
            recommendations.append("Consider offering annual contract discount")
        
        return {
            "success": True,
            "prediction": {
                "churn_label": churn_label,
                "churn_probability": churn_prob,
                "probability_percent": f"{churn_prob * 100:.2f}%",
                "prediction": "likely to churn" if churn_label == 1 else "not likely to churn",
                "shap_values": shap_values
            },
            "insights": {
                "risk_level": risk_level,
                "top_features": top_features,
                "key_observations": [
                    f"Contract type: {contract}",
                    f"Tenure: {customer_data.get('tenure', 0)} months",
                    f"Monthly charges: ${customer_data.get('MonthlyCharges', 0):.2f}"
                ],
                "recommendations": recommendations
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to generate insights: {str(e)}")

@router.get("/simple/status")
async def get_simple_status():
    """Get simple status without AI dependencies."""
    return {
        "success": True,
        "service": "Churn Prediction System",
        "prediction_available": inference_service is not None,
        "ai_enabled": False,  # AI disabled for now
        "features": [
            "Single customer prediction",
            "Bulk CSV prediction",
            "Basic insights and recommendations",
            "Email reports",
            "Dashboard analytics"
        ],
        "note": "AI features temporarily disabled for performance"
    }