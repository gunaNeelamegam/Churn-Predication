from pydantic import BaseModel
from typing import Dict, Any, Optional
import numpy as np

class ChurnPredictionOutput(BaseModel):
    """Schema for prediction output."""
    churn_label: int
    churn_probability: float
    prediction: str
    probability_percent: str
    shap_values: Dict[str, float] = {}
    pie_chart_json: Optional[Dict[str, Any]] = None
    
    class Config:
        # Allow arbitrary types and add numpy serialization
        arbitrary_types_allowed = True
        json_encoders = {
            np.ndarray: lambda x: x.tolist()  # Convert numpy arrays to lists
        }