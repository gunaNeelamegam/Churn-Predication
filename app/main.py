import os
from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from contextlib import asynccontextmanager
import os
import traceback
from datetime import datetime
from pathlib import Path
import pandas as pd
import json

# Import session middleware
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.core.database import init_db, engine
from app.models.user import Base
from app.services.inference_service import InferenceService

logger = setup_logging()

# Initialize inference service globally
inference_service = None

def initialize_inference_service():
    """Initialize the inference service"""
    global inference_service
    try:
        inference_service = InferenceService(
            model_path=settings.MODEL_PATH,
            preprocessor_path=settings.PREPROCESSOR_PATH,
            metadata_path=settings.METADATA_PATH
        )
        logger.info("✅ Inference service initialized successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Could not initialize inference service: {e}")
        return False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    logger.info("Starting Customer Churn AI System...")
    
    try:
        # Create database tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created")
        
        # Initialize admin user
        from app.core.database import SessionLocal
        db = SessionLocal()
        try:
            from app.services.auth_service import init_admin_user
            init_admin_user(db)
            logger.info("Admin user initialized")
        except Exception as e:
            logger.warning(f"Could not initialize admin user: {e}")
        finally:
            db.close()
        
        # Create necessary directories
        os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(settings.DATA_DIR, exist_ok=True)
        os.makedirs(settings.ARTIFACTS_DIR, exist_ok=True)
        os.makedirs(settings.REPORT_OUTPUT_DIR, exist_ok=True)
        logger.info("Directories created")
        
        # Initialize inference service
        if initialize_inference_service():
            logger.info(f"✅ Model loaded from: {settings.MODEL_PATH}")
        else:
            logger.warning("⚠️  Model not loaded. Please train the model first.")
        
        logger.info(f"Upload folder: {settings.UPLOAD_FOLDER}")
        
    except Exception as e:
        logger.error(f"Startup error: {e}")
        logger.error(traceback.format_exc())
        # Don't crash on startup errors
    
    yield
    
    # Shutdown
    logger.info("Shutting down Customer Churn AI System...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# ADD SESSION MIDDLEWARE HERE - CRITICAL!
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="session",
    max_age=14*24*60*60,  # 14 days
    same_site="lax",
    https_only=False  # Set to True in production with HTTPS
)

templates = Jinja2Templates(directory="app/frontend/templates")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_FOLDER), name="uploads")
app.mount("/static", StaticFiles(directory="app/frontend/static"), name="static")

# Import and include routers
from app.api.health import router as health_router
from app.api.predict import router as predict_router
from app.api.report import router as report_router
from app.api.mail import router as mail_router
from app.api.insights import router as insights_router
from app.api.auth import router as auth_router
from app.api.dashboard import router as dashboard_router
from app.api.simple_insights import router as simple_insights_router

app.include_router(health_router, prefix=settings.API_V1_STR, tags=["health"])
app.include_router(predict_router, prefix=settings.API_V1_STR, tags=["prediction"])
app.include_router(report_router, prefix=settings.API_V1_STR, tags=["reports"])
app.include_router(mail_router, prefix=settings.API_V1_STR, tags=["email"])
app.include_router(insights_router, prefix=settings.API_V1_STR, tags=["ai-insights"])
app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["authentication"])
app.include_router(dashboard_router, prefix=settings.API_V1_STR, tags=["dashboard"])
app.include_router(simple_insights_router, prefix=settings.API_V1_STR, tags=["simple-insights"])

def flash(request: Request, message: str, category: str = "info"):
    """Add flash message to session"""
    if "flash" not in request.session:
        request.session["flash"] = []
    request.session["flash"].append({"message": message, "category": category})

def get_flashed_messages(request: Request):
    """Get and clear flash messages"""
    messages = request.session.get("flash", [])
    request.session["flash"] = []
    return messages

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Home page with flash messages"""
    messages = get_flashed_messages(request)
    
    # Check if model is available
    model_available = inference_service is not None
    
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "session": {},
            "flash_messages": messages,
            "model_available": model_available
        }
    )

@app.post("/predict-form")
async def predict_form(
    request: Request,
    gender: str = Form(...),
    SeniorCitizen: str = Form(...),
    Partner: str = Form(...),
    Dependents: str = Form(...),
    tenure: float = Form(...),
    PhoneService: str = Form(...),
    InternetService: str = Form(...),
    Contract: str = Form(...),
    PaperlessBilling: str = Form(...),
    PaymentMethod: str = Form(...),
    MonthlyCharges: float = Form(...),
    TotalCharges: float = Form(...)
):
    """Handle form submission for single prediction."""
    if inference_service is None:
        raise HTTPException(status_code=503, detail="Model not available.")
    
    try:
        input_dict = {
            "gender": gender,
            "SeniorCitizen": int(SeniorCitizen),
            "Partner": Partner,
            "Dependents": Dependents,
            "tenure": tenure,
            "PhoneService": PhoneService,
            "InternetService": InternetService,
            "Contract": Contract,
            "PaperlessBilling": PaperlessBilling,
            "PaymentMethod": PaymentMethod,
            "MonthlyCharges": MonthlyCharges,
            "TotalCharges": TotalCharges
        }
        
        df = pd.DataFrame([input_dict])
        label, proba, shap_values = inference_service.predict_single(df)
        
        pie_chart = inference_service.create_pie_chart(proba)
        
        if shap_values:
            sorted_shap = dict(sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)[:10])
        else:
            sorted_shap = {}
        
        from fastapi.templating import Jinja2Templates
        templates = Jinja2Templates(directory="app/frontend/templates")
        
        return templates.TemplateResponse(
            name="result.html",
            context={
                "session": {},
                "request": request,
                "result_label": "likely to churn" if label == 1 else "not likely to churn",
                "probability_percent": f"{proba * 100:.2f}",
                "churn_probability": proba,
                "churn_label": label,
                "shap": sorted_shap,
                "pie_chart_json": json.dumps(pie_chart) if pie_chart else None
            }
        )
        
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=400, detail=f"Prediction failed: {str(e)}")

@app.post("/predict_csv", response_class=HTMLResponse)
async def predict_csv(
    request: Request,
    file: UploadFile = File(...)
):
    """
    Handle CSV file upload and bulk prediction with HTML response.
    This matches your old Flask route behavior.
    """
    # Check if model is available
    if inference_service is None:
        flash(request, "Model not available. Please train the model first.", "warning")
        return RedirectResponse(url="/", status_code=303)
    
    # Validate file
    if not file.filename:
        flash(request, "No file selected", "warning")
        return RedirectResponse(url="/", status_code=303)
    
    if not file.filename.lower().endswith('.csv'):
        flash(request, "Please upload a CSV file", "warning")
        return RedirectResponse(url="/", status_code=303)
    
    # Generate safe filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    original_name = Path(file.filename).stem
    safe_filename = f"{timestamp}_{original_name}.csv"
    saved_path = os.path.join(settings.UPLOAD_FOLDER, safe_filename)
    
    try:
        # Save file
        content = await file.read()
        with open(saved_path, 'wb') as f:
            f.write(content)
        
        # Read CSV
        df = pd.read_csv(saved_path)
        
        if df.empty:
            flash(request, "CSV file is empty", "warning")
            os.unlink(saved_path)  # Clean up
            return RedirectResponse(url="/", status_code=303)
        
        # Make predictions
        preds_df = inference_service.predict_bulk(df)
        
        # Save predictions
        out_name = f"{original_name}_predictions_{timestamp}.csv"
        out_path = os.path.join(settings.UPLOAD_FOLDER, out_name)
        preds_df.to_csv(out_path, index=False)
        
        # Get charts - these are already JSON strings from create_bulk_charts()
        charts_dict = inference_service.create_bulk_charts(preds_df)
        
        # Debug output
        logger.info(f"Charts created: {list(charts_dict.keys())}")
        for chart_name, chart_data in charts_dict.items():
            if chart_data and isinstance(chart_data, str):
                logger.info(f"Chart '{chart_name}' is string of length: {len(chart_data)}")
                if len(chart_data) < 100:
                    logger.info(f"Chart '{chart_name}' content: {chart_data}")
        
        # Process charts - handle both string and dict formats
        charts_json = {}
        for chart_name, chart_data in charts_dict.items():
            if chart_data:
                if isinstance(chart_data, str):
                    # It's already a JSON string, use it directly
                    charts_json[chart_name] = chart_data
                else:
                    # It's a dict or other type, try to serialize it
                    try:
                        charts_json[chart_name] = json.dumps(chart_data)
                    except Exception as e:
                        logger.warning(f"Could not serialize chart {chart_name}: {e}")
                        # Create a simple placeholder if serialization fails
                        charts_json[chart_name] = json.dumps({
                            "data": [{
                                "type": "pie",
                                "values": [1],
                                "labels": ["Chart Error"],
                                "marker": {"colors": ["#FF6B6B"]}
                            }],
                            "layout": {
                                "title": f"{chart_name} (Error)",
                                "paper_bgcolor": "white",
                                "plot_bgcolor": "white"
                            }
                        })
            else:
                # Create empty placeholder for missing chart
                charts_json[chart_name] = json.dumps({
                    "data": [],
                    "layout": {
                        "title": f"{chart_name} (No Data)",
                        "paper_bgcolor": "white",
                        "plot_bgcolor": "white"
                    }
                })
        
        # Clean up the uploaded file
        if os.path.exists(saved_path):
            os.unlink(saved_path)
        
        # Calculate statistics
        churn_count = int(preds_df['churn_label'].sum())
        total_records = len(preds_df)
        no_churn_count = total_records - churn_count
        
        # Create the HTML table
        html_table = preds_df.head(100).to_html(
            classes='table table-striped table-bordered table-hover',
            index=False,
            border=0,
            na_rep='',
            float_format=lambda x: f'{x:.4f}'
        )
        
        # Render template with results
        return templates.TemplateResponse(
            request=request,
            name="bulk_result.html",
            context={
                "session": {},
                "table": html_table,
                "download_file": out_name,
                "charts_json": charts_json,
                "total_records": total_records,
                "churn_count": churn_count,
                "no_churn_count": no_churn_count,
                "churn_rate": f"{(churn_count/total_records*100):.1f}" if total_records > 0 else "0.0",
                "flash_messages": get_flashed_messages(request)
            }
        )
        
    except pd.errors.EmptyDataError:
        flash(request, "CSV file is empty or corrupt", "danger")
        if os.path.exists(saved_path):
            os.unlink(saved_path)
        return RedirectResponse(url="/", status_code=303)
    except pd.errors.ParserError:
        flash(request, "Invalid CSV file format", "danger")
        if os.path.exists(saved_path):
            os.unlink(saved_path)
        return RedirectResponse(url="/", status_code=303)
    except Exception as exc:
        logger.error(f"Bulk prediction error: {exc}")
        logger.error(traceback.format_exc())
        flash(request, f"Bulk prediction failed: {str(exc)}", "danger")
        if os.path.exists(saved_path):
            os.unlink(saved_path)
        return RedirectResponse(url="/", status_code=303)
    
    
@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download file from uploads directory"""
    file_path = os.path.join(settings.UPLOAD_FOLDER, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="text/csv"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )