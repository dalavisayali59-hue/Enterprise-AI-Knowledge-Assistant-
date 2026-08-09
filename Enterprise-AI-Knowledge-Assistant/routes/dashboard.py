from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from database.crud import get_dashboard_counts, get_user_documents, get_recent_predictions, get_user_chat_history
from utils.helpers import json_response

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard")
@login_required
def dashboard():
    counts = get_dashboard_counts()
    recent_docs = get_user_documents(current_user.id)[:5]
    churn_preds, fraud_preds = get_recent_predictions(limit=5)
    return render_template(
        "dashboard.html",
        counts=counts,
        recent_docs=recent_docs,
        churn_preds=churn_preds,
        fraud_preds=fraud_preds
    )

@dashboard_bp.route("/api/dashboard-stats")
@login_required
def dashboard_stats_api():
    counts = get_dashboard_counts()
    return json_response(True, "Dashboard stats fetched.", data=counts)
