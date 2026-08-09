from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from ml.predict_customer_churn import predict_churn
from ann.predict_fraud import predict_fraud
from database.crud import save_customer_prediction, save_fraud_prediction, record_activity, log_event
from utils.helpers import json_response

prediction_bp = Blueprint("prediction", __name__)

@prediction_bp.route("/prediction")
@login_required
def prediction_page():
    return render_template("prediction.html")

@prediction_bp.route("/predict-churn", methods=["POST"])
@login_required
def predict_churn_api():
    data = request.get_json() if request.is_json else request.form.to_dict()

    required_fields = ["credit_score", "geography", "gender", "age", "tenure", "balance", "num_of_products", "has_cr_card", "is_active_member", "estimated_salary"]
    for field in required_fields:
        if field not in data or data[field] is None:
            return json_response(False, f"Missing required field: '{field}'", status_code=400)

    try:
        result = predict_churn(data)
        
        # Save to MySQL
        pred_record = save_customer_prediction(
            user_id=current_user.id,
            data=data,
            prediction=result["prediction"],
            probability=result["probability"]
        )

        record_activity(current_user.id, "CHURN_PREDICTION", f"Ran churn analysis (Probability: {result['percentage']}%)")
        log_event(current_user.id, "ML_PREDICT_CHURN", "INFO", f"Churn Risk: {result['risk_level']} ({result['percentage']}%)")

        res_data = result.copy()
        res_data["id"] = pred_record.id
        return json_response(True, "Customer Churn Prediction evaluated successfully.", data=res_data)

    except Exception as e:
        return json_response(False, f"Prediction error: {str(e)}", status_code=500)

@prediction_bp.route("/predict-fraud", methods=["POST"])
@login_required
def predict_fraud_api():
    data = request.get_json() if request.is_json else request.form.to_dict()

    required_fields = ["amount", "transaction_hour", "distance_from_home", "distance_from_last_transaction", "ratio_to_median_purchase_price", "repeat_retailer", "used_chip", "used_pin_number", "online_order"]
    for field in required_fields:
        if field not in data or data[field] is None:
            return json_response(False, f"Missing required field: '{field}'", status_code=400)

    try:
        result = predict_fraud(data)

        # Save to MySQL
        pred_record = save_fraud_prediction(
            user_id=current_user.id,
            data=data,
            prediction=result["prediction"],
            probability=result["probability"]
        )

        record_activity(current_user.id, "FRAUD_PREDICTION", f"Ran ANN Fraud Detection (Score: {result['percentage']}%)")
        log_event(current_user.id, "ANN_PREDICT_FRAUD", "INFO", f"Fraud Result: {result['status']} ({result['percentage']}%)")

        res_data = result.copy()
        res_data["id"] = pred_record.id
        return json_response(True, "ANN Fraud Prediction evaluated successfully.", data=res_data)

    except Exception as e:
        return json_response(False, f"Prediction error: {str(e)}", status_code=500)
