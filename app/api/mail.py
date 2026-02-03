from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any, Optional
import pandas as pd
from pydantic import BaseModel, EmailStr, Field

from app.core.config import settings
from app.services.email_service import EmailService
from app.services.inference_service import InferenceService

router = APIRouter(
    prefix="/mail",
    tags=["email"]
)
email_service = EmailService()

# Initialize inference service for email reports
inference_service = None
try:
    inference_service = InferenceService(
        model_path=settings.MODEL_PATH,
        preprocessor_path=settings.PREPROCESSOR_PATH,
        metadata_path=settings.METADATA_PATH
    )
except Exception as e:
    print(f"Warning: Could not initialize inference service for email: {e}")

# Pydantic models
class EmailRequest(BaseModel):
    to_emails: List[EmailStr]
    subject: str
    body: str
    cc_emails: Optional[List[EmailStr]] = None
    bcc_emails: Optional[List[EmailStr]] = None

class ChurnReportRequest(BaseModel):
    to_emails: List[EmailStr]
    customer_data: Dict[str, Any]
    subject: Optional[str] = None
    additional_notes: Optional[str] = None

class BulkReportRequest(BaseModel):
    to_emails: List[EmailStr]
    predictions_data: List[Dict[str, Any]]  # List of predictions
    original_filename: str

class PredictAndSendRequest(BaseModel):
    to_emails: List[EmailStr]
    customer_data: Dict[str, Any]
    subject: Optional[str] = None
    additional_notes: Optional[str] = None


@router.post("/send")
async def send_email(email_request: EmailRequest):
    """Send a custom email."""
    try:
        success = email_service.send_email(
            to_emails=email_request.to_emails,
            subject=email_request.subject,
            body=email_request.body,
            cc_emails=email_request.cc_emails,
            bcc_emails=email_request.bcc_emails
        )
        
        return {
            "success": success,
            "message": "Email sent successfully" if success else "Failed to send email",
            "recipients": len(email_request.to_emails)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Email sending failed: {str(e)}")

@router.post("/send/churn-report")
async def send_churn_report(report_request: ChurnReportRequest, background_tasks: BackgroundTasks):
    """Send churn prediction report email."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([report_request.customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        # Create prediction result
        prediction_result = {
            "churn_label": int(label),
            "churn_probability": float(proba),
            "probability_percent": f"{proba * 100:.2f}%",
            "prediction": "likely to churn" if label == 1 else "not likely to churn",
            "shap_values": shap_values
        }
        
        # Send email in background
        background_tasks.add_task(
            email_service.send_churn_report_email,
            report_request.to_emails,
            report_request.customer_data,
            prediction_result,
            report_request.subject,
            report_request.additional_notes
        )
        
        return {
            "success": True,
            "message": "Churn report email queued for sending",
            "prediction": prediction_result,
            "recipients": len(report_request.to_emails)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to send churn report: {str(e)}")

@router.post("/send/bulk-report")
async def send_bulk_report(report_request: BulkReportRequest, background_tasks: BackgroundTasks):
    """Send bulk prediction results via email."""
    try:
        # Convert to DataFrame
        predictions_df = pd.DataFrame(report_request.predictions_data)
        
        # Validate required columns
        required_cols = ['churn_probability', 'churn_label']
        for col in required_cols:
            if col not in predictions_df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {col}"
                )
        
        # Send email in background
        background_tasks.add_task(
            email_service.send_bulk_report_email,
            report_request.to_emails,
            predictions_df,
            report_request.original_filename
        )
        
        return {
            "success": True,
            "message": "Bulk report email queued for sending",
            "records": len(predictions_df),
            "recipients": len(report_request.to_emails)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to send bulk report: {str(e)}")

@router.get("/test")
async def test_email_config():
    """Test email configuration."""
    test_config = {
        "smtp_server": settings.SMTP_SERVER,
        "smtp_port": settings.SMTP_PORT,
        "from_email": settings.FROM_EMAIL,
        "smtp_username_set": bool(settings.SMTP_USERNAME),
        "smtp_password_set": bool(settings.SMTP_PASSWORD)
    }
    
    # Test connection
    try:
        import smtplib
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                test_config["connection_successful"] = True
            else:
                test_config["connection_successful"] = False
                test_config["message"] = "Credentials not set"
    except Exception as e:
        test_config["connection_successful"] = False
        test_config["error"] = str(e)
    
    return {
        "email_config": test_config,
        "note": "Update SMTP_USERNAME and SMTP_PASSWORD in .env file for full functionality"
    }

@router.post("/send/predict-and-report")
async def predict_and_send_report(
    request: PredictAndSendRequest,
    background_tasks: BackgroundTasks = None
):
    """Make prediction and send report in one call."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Prediction service not available")
    
    try:
        # Make prediction
        df = pd.DataFrame([request.customer_data])
        label, proba, shap_values = inference_service.predict_single(df)
        
        prediction_result = {
            "churn_label": int(label),
            "churn_probability": float(proba),
            "probability_percent": f"{proba * 100:.2f}%",
            "prediction": "likely to churn" if label == 1 else "not likely to churn",
            "shap_values": shap_values
        }
        
        # Send email
        if background_tasks:
            background_tasks.add_task(
                email_service.send_churn_report_email,
                request.to_emails,
                request.customer_data,
                prediction_result,
                request.subject,
                request.additional_notes
            )
            message = "Email queued for background sending"
        else:
            success = email_service.send_churn_report_email(
                request.to_emails,
                request.customer_data,
                prediction_result,
                request.subject,
                request.additional_notes
            )
            message = "Email sent successfully" if success else "Failed to send email"
        
        return {
            "success": True,
            "message": message,
            "prediction": prediction_result,
            "email_sent_in_background": background_tasks is not None
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process request: {str(e)}")