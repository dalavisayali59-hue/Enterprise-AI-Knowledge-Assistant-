import os
from flask import Flask, render_template, redirect, url_for, flash
from flask_login import LoginManager
from config import config_by_name
from database.db import db
from database.models import User
from database.crud import get_user_by_id, create_user, log_event

# Import Blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.chat import chat_bp
from routes.upload import upload_bp
from routes.prediction import prediction_bp
from routes.analytics import analytics_bp
from routes.admin import admin_bp

def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_CONFIG", "dev")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return get_user_by_id(user_id)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(admin_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("index.html", error="404 Page Not Found"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template("index.html", error="500 Internal Server Error"), 500

    # Ensure Upload & Model Directories Exist & Auto-seed Admin
    with app.app_context():
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        os.makedirs(app.config["CHROMA_PERSIST_DIR"], exist_ok=True)
        os.makedirs(app.config["ML_MODEL_DIR"], exist_ok=True)
        os.makedirs(app.config["ANN_MODEL_DIR"], exist_ok=True)
        
        try:
            db.create_all()
            # Seed default admin if missing
            if not User.query.filter_by(username="admin").first():
                admin = create_user("admin", "admin@enterprise.com", "admin123", role="admin")
                print(f"[INIT] Created default admin account: admin / admin123")
            if not User.query.filter_by(username="john_doe").first():
                create_user("john_doe", "john@enterprise.com", "user123", role="user")
                print(f"[INIT] Created default user account: john_doe / user123")
        except Exception as err:
            print(f"[INIT WARNING] Table creation check: {err}")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
