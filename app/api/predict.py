from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any
import json
import numpy as np

from app.core.config import settings
from app.schemas.churn_input import ChurnSingleInput
from app.schemas.churn_output import  ChurnPredictionOutput
from app.services.inference_service import InferenceService

router = APIRouter()

# Initialize inference service
inference_service = None
try:
    inference_service = InferenceService(
        model_path=settings.MODEL_PATH,
        preprocessor_path=settings.PREPROCESSOR_PATH,
        metadata_path=settings.METADATA_PATH
    )
    print(f"✅ Inference service initialized successfully!")
    print(f"   Model: {settings.MODEL_PATH}")
    print(f"   Preprocessor: {settings.PREPROCESSOR_PATH}")
    print(f"   Metadata: {settings.METADATA_PATH}")
except Exception as e:
    print(f"❌ Could not initialize inference service: {e}")
    inference_service = None

def convert_numpy_types(obj):
    """Recursively convert numpy types to Python native types."""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    else:
        return obj

@router.post("/predict", response_model=ChurnPredictionOutput)
async def predict(input_data: ChurnSingleInput):
    """Make a single prediction."""
    if inference_service is None:
        raise HTTPException(
            status_code=503, 
            detail=f"Model not available. Please check model files."
        )
    
    try:
        print(f"📊 Making prediction with data...")
        
        # Convert input to DataFrame
        df = pd.DataFrame([input_data.dict()])
        
        # Make prediction
        label, proba, shap_values = inference_service.predict_single(df)
        
        # Create visualization
        pie_chart = inference_service.create_pie_chart(proba)
        
        # Ensure all values are serializable
        result = {
            "churn_label": int(label),  # Convert to Python int
            "churn_probability": float(proba),  # Convert to Python float
            "prediction": "likely to churn" if label == 1 else "not likely to churn",
            "probability_percent": f"{proba * 100:.2f}",
            "shap_values": convert_numpy_types(shap_values),
            "pie_chart_json": convert_numpy_types(pie_chart)
        }
        
        return result
    except Exception as e:
        import traceback
        print(f"❌ Prediction error: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=400, detail=f"Prediction failed: {str(e)}")

@router.post("/predict/bulk")
async def predict_bulk(file: UploadFile = File(...)):
    """Make bulk predictions from CSV file."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Model not available.")
    
    # Check file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read CSV file
        contents = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(contents))
        print(f"📁 Processing file: {file.filename}, Records: {len(df)}")
        
        # Make predictions
        predictions_df = inference_service.predict_bulk(df)
        
        # Save predictions
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_name = os.path.splitext(file.filename)[0]
        output_filename = f"{original_name}_predictions_{timestamp}.csv"
        output_path = os.path.join(settings.UPLOAD_FOLDER, output_filename)
        
        # Ensure upload directory exists
        os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
        
        # Save file
        predictions_df.to_csv(output_path, index=False)
        print(f"💾 Saved predictions to: {output_path}")
        
        # Create visualizations
        charts = inference_service.create_bulk_charts(predictions_df)
        
        # Get sample data for response
        sample_data = predictions_df.head(10).to_dict(orient='records')
        
        return {
            "message": "Predictions completed successfully",
            "download_file": output_filename,
            "sample_data": convert_numpy_types(sample_data),
            "total_records": int(len(predictions_df)),
            "churn_count": int(predictions_df['churn_label'].sum()),
            "no_churn_count": int(len(predictions_df) - predictions_df['churn_label'].sum()),
            "charts": convert_numpy_types(charts)
        }
    except Exception as e:
        import traceback
        print(f"❌ Bulk prediction error: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=400, detail=f"Bulk prediction failed: {str(e)}")

@router.get("/download/{filename}")
async def download_file(filename: str):
    """Download prediction results file."""
    file_path = os.path.join(settings.UPLOAD_FOLDER, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="text/csv"
    )

@router.get("/model/status")
async def model_status():
    """Check model status."""
    model_files = {
        "model": {
            "path": settings.MODEL_PATH,
            "exists": os.path.exists(settings.MODEL_PATH)
        },
        "preprocessor": {
            "path": settings.PREPROCESSOR_PATH,
            "exists": os.path.exists(settings.PREPROCESSOR_PATH)
        },
        "metadata": {
            "path": settings.METADATA_PATH,
            "exists": os.path.exists(settings.METADATA_PATH)
        }
    }
    
    return {
        "service_initialized": inference_service is not None,
        "files": model_files
    }