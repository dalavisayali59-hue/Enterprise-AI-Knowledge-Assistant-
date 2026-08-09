# Routes Package
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.chat import chat_bp
from routes.upload import upload_bp
from routes.prediction import prediction_bp
from routes.analytics import analytics_bp
from routes.admin import admin_bp

__all__ = [
    "auth_bp",
    "dashboard_bp",
    "chat_bp",
    "upload_bp",
    "prediction_bp",
    "analytics_bp",
    "admin_bp",
]
