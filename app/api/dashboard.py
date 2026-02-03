from fastapi import APIRouter, HTTPException, Request
from typing import Dict, Any
from app.services.dashboard_service import DashboardService
from fastapi.templating import Jinja2Templates
import json

router = APIRouter()
dashboard_service = DashboardService()
templates = Jinja2Templates(directory="app/frontend/templates")

@router.get("/dashboard")
async def get_dashboard(request: Request):
    """Get dashboard visualizations."""
    try:
        figures = dashboard_service.build_dashboard_figures()
        return templates.TemplateResponse(
            name="dashboard.html",
            context={
                "request": request,
                "session": {},
                "figures_json": json.dumps(figures)
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Dashboard error: {str(e)}"
        )

@router.get("/dashboard/summary")
async def get_dashboard_summary():
    """Get dashboard summary statistics."""
    try:
        figures = dashboard_service.build_dashboard_figures()
        
        summary = {
            "overall_churn_rate": figures.get('overall_churn_rate', {}).get('value'),
            "has_contract_data": 'churn_by_contract' in figures,
            "has_tenure_data": 'churn_by_tenure' in figures,
            "figure_count": len([k for k in figures.keys() if k != 'overall_churn_rate'])
        }
        
        return {
            "success": True,
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Dashboard summary error: {str(e)}"
        )