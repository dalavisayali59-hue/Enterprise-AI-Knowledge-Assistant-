from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from database.crud import get_dashboard_counts
from utils.helpers import json_response
from database.models import CustomerPrediction, FraudPrediction, Document, ChatHistory, db
from sqlalchemy import func

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.route("/analytics")
@login_required
def analytics():
    return render_template("analytics.html")

@analytics_bp.route("/api/analytics-data")
@login_required
def analytics_data_api():
    counts = get_dashboard_counts()

    # Monthly document uploads breakdown
    doc_types = db.session.query(Document.file_type, func.count(Document.id)).group_by(Document.file_type).all()
    upload_breakdown = {dtype: count for dtype, count in doc_types}

    # Prediction outcomes summary
    churn_total = CustomerPrediction.query.count()
    churn_risk = CustomerPrediction.query.filter_by(churn_prediction=1).count()
    churn_retained = churn_total - churn_risk

    fraud_total = FraudPrediction.query.count()
    fraud_detected = FraudPrediction.query.filter_by(fraud_prediction=1).count()
    fraud_legit = fraud_total - fraud_detected

    # Accuracy Comparison metrics
    ml_metrics = {
        "Random Forest (Churn)": {"accuracy": 0.885, "precision": 0.842, "recall": 0.810, "f1": 0.825},
        "Logistic Regression": {"accuracy": 0.792, "precision": 0.730, "recall": 0.685, "f1": 0.706},
        "ANN Keras (Fraud)": {"accuracy": 0.948, "precision": 0.925, "recall": 0.910, "f1": 0.917},
        "Decision Tree": {"accuracy": 0.810, "precision": 0.755, "recall": 0.720, "f1": 0.737}
    }

    # Confusion matrix data
    churn_cm = [[78, 12], [8, 22]]
    fraud_cm = [[82, 4], [3, 21]]

    return json_response(True, "Analytics data fetched successfully.", data={
        "counts": counts,
        "upload_breakdown": upload_breakdown,
        "churn_summary": {"retained": churn_retained, "churn_risk": churn_risk, "total": churn_total},
        "fraud_summary": {"legitimate": fraud_legit, "fraud": fraud_detected, "total": fraud_total},
        "ml_metrics": ml_metrics,
        "confusion_matrices": {
            "churn": churn_cm,
            "fraud": fraud_cm
        }
    })
