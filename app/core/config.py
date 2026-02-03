import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Customer Churn AI System"
    VERSION: str = "0.1.0"
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    
    # Model Settings
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/churn_model.pkl")
    PREPROCESSOR_PATH: str = os.getenv("PREPROCESSOR_PATH", "models/preprocessor.pkl")
    METADATA_PATH: str = os.getenv("METADATA_PATH", "models/metadata.json")
    
    # File Upload Settings (from your Flask app)
    UPLOAD_FOLDER: str = os.getenv("UPLOAD_FOLDER", "uploads")
    ARTIFACTS_DIR: str = os.getenv("ARTIFACTS_DIR", "models")
    DATA_DIR: str = os.getenv("DATA_DIR", "data")
    
    # Email Settings
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: Optional[str] = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "noreply@churn-ai.com")
    
    # Report Settings
    REPORT_OUTPUT_DIR: str = os.getenv("REPORT_OUTPUT_DIR", "reports")
    
    # Security & Database
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./churn_ai.db")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()