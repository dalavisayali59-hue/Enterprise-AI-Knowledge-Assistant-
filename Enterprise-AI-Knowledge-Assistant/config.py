import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    """Base Configuration Class."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "enterprise-ai-super-secret-key-2026-change-in-prod")
    
    # MySQL Database Settings (Default fallback to SQLite if MySQL env is not set)
    DB_USER = os.environ.get("MYSQL_USER", "root")
    DB_PASSWORD = os.environ.get("MYSQL_PASSWORD", "password")
    DB_HOST = os.environ.get("MYSQL_HOST", "localhost")
    DB_PORT = os.environ.get("MYSQL_PORT", "3306")
    DB_NAME = os.environ.get("MYSQL_DB", "enterprise_ai_db")
    
    # Use MySQL URI if MYSQL_HOST is specified, otherwise default to local SQLite for instant out-of-box execution
    USE_MYSQL = os.environ.get("USE_MYSQL", "false").lower() == "true"
    if USE_MYSQL:
        SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    else:
        SQLITE_DB_PATH = BASE_DIR / "enterprise_ai.db"
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{SQLITE_DB_PATH}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File Upload Configuration
    UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
    ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max limit
    
    # RAG Vector Store & ChromaDB Configuration
    CHROMA_PERSIST_DIR = BASE_DIR / "rag" / "chroma_db"
    EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
    
    # Model Artifact Paths
    ML_MODEL_DIR = BASE_DIR / "ml"
    CHURN_MODEL_PATH = ML_MODEL_DIR / "model.pkl"
    CHURN_SCALER_PATH = ML_MODEL_DIR / "scaler.pkl"
    
    ANN_MODEL_DIR = BASE_DIR / "ann"
    FRAUD_MODEL_PATH = ANN_MODEL_DIR / "fraud_model.h5"
    FRAUD_SCALER_PATH = ANN_MODEL_DIR / "scaler.pkl"

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

config_by_name = {
    "dev": DevelopmentConfig,
    "prod": ProductionConfig,
    "test": TestingConfig,
    "default": DevelopmentConfig
}
