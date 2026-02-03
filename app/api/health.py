from fastapi import APIRouter, Depends
from typing import Dict
import psutil
import os

router = APIRouter()

@router.get("/health")
async def health_check() -> Dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "churn-ai-system",
        "memory_usage": f"{psutil.Process(os.getpid()).memory_percent():.2f}%",
        "timestamp": "2024-01-15T10:30:00Z"  # In production, use datetime.utcnow().isoformat()
    }

@router.get("/ai/health")
async def get_ai_health():
    """Check health of AI models."""
    try:
        status = ai_service.get_model_status()
        
        # Check if any models are actually responding
        working_models = []
        for model_name, model_info in status.items():
            if model_name != "configuration" and model_info.get("available"):
                working_models.append(model_name)
        
        return {
            "success": True,
            "status": "healthy" if working_models else "degraded",
            "models": status,
            "working_models": working_models,
            "total_models": len(working_models),
            "recommendation": "Enable Ollama for local AI" if not working_models else None
        }
    except Exception as e:
        return {
            "success": False,
            "status": "unhealthy",
            "error": str(e),
            "models": {},
            "working_models": [],
            "recommendation": "Check AI model configuration in .env file"
        }