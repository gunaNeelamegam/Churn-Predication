from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ChurnSingleInput(BaseModel):
    """Schema for single prediction input."""
    # Add your actual features here based on your model
    # Example features from typical churn datasets:
    tenure: Optional[float] = None
    MonthlyCharges: Optional[float] = None
    TotalCharges: Optional[float] = None
    Contract: Optional[str] = None
    PaymentMethod: Optional[str] = None
    PaperlessBilling: Optional[str] = None
    gender: Optional[str] = None
    SeniorCitizen: Optional[int] = None
    Partner: Optional[str] = None
    Dependents: Optional[str] = None
    PhoneService: Optional[str] = None
    MultipleLines: Optional[str] = None
    InternetService: Optional[str] = None
    OnlineSecurity: Optional[str] = None
    OnlineBackup: Optional[str] = None
    DeviceProtection: Optional[str] = None
    TechSupport: Optional[str] = None
    StreamingTV: Optional[str] = None
    StreamingMovies: Optional[str] = None
    
    class Config:
        extra = "allow"  # Allow extra fields for flexibility
