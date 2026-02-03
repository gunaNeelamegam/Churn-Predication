from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from app.services.report_service import ReportService
from app.services.inference_service import InferenceService
from app.core.config import settings

router = APIRouter()

# Initialize services
inference_service = None
report_service = None

try:
    inference_service = InferenceService(
        model_path=settings.MODEL_PATH,
        preprocessor_path=settings.PREPROCESSOR_PATH,
        metadata_path=settings.METADATA_PATH
    )
    report_service = ReportService(inference_service)
except Exception as e:
    print(f"Warning: Could not initialize report service: {e}")

@router.post("/report/generate/{customer_id}")
async def generate_report(customer_id: str, customer_data: Dict[str, Any]):
    """Generate a churn prediction report for a customer."""
    if report_service is None:
        raise HTTPException(
            status_code=503, 
            detail="Report service not available. Check model initialization."
        )
    
    try:
        report = report_service.generate_customer_report(customer_id, customer_data)
        return {
            "success": True,
            "message": "Report generated successfully",
            "report": report
        }
    except Exception as e:
        raise HTTPException(
            status_code=400, 
            detail=f"Failed to generate report: {str(e)}"
        )

@router.get("/report/{report_filename}")
async def get_report(report_filename: str):
    """Retrieve a specific report."""
    if report_service is None:
        raise HTTPException(status_code=503, detail="Report service not available")
    
    report = report_service.get_report(report_filename)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return {
        "success": True,
        "report": report
    }

@router.get("/reports/list")
async def list_reports():
    """List all available reports."""
    if report_service is None:
        raise HTTPException(status_code=503, detail="Report service not available")
    
    reports = report_service.list_reports()
    return {
        "success": True,
        "count": len(reports),
        "reports": reports
    }