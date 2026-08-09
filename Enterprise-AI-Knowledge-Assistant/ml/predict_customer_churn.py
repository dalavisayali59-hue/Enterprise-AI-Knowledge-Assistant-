import os
import pickle
import numpy as np
from ml.preprocessing import Preprocessor

class ChurnPredictor:
    """Inference engine for Customer Churn prediction."""
    def __init__(self, model_path="ml/model.pkl", scaler_path="ml/scaler.pkl"):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.scaler = None
        self.preprocessor = Preprocessor()
        self.load_artifacts()

    def load_artifacts(self):
        """Load trained scikit-learn model and scaler."""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            with open(self.model_path, "rb") as f:
                self.model = pickle.load(f)
            with open(self.scaler_path, "rb") as f:
                self.scaler = pickle.load(f)
                self.preprocessor.scaler = self.scaler

    def predict(self, input_data):
        """
        Run churn inference on input features.
        Returns prediction (0 or 1), probability (0.0 to 1.0), and risk level.
        """
        if self.model is None or self.scaler is None:
            self.load_artifacts()
            if self.model is None:
                # Fallback rule-based heuristic if model is not yet saved
                return self._fallback_prediction(input_data)
                
        X_scaled = self.preprocessor.transform_single_input(input_data)
        prediction = int(self.model.predict(X_scaled)[0])
        
        if hasattr(self.model, "predict_proba"):
            probability = float(self.model.predict_proba(X_scaled)[0][1])
        else:
            probability = float(prediction)

        risk_level = "High" if probability >= 0.6 else ("Medium" if probability >= 0.3 else "Low")
        
        return {
            "prediction": prediction,
            "probability": round(probability, 4),
            "percentage": round(probability * 100, 2),
            "risk_level": risk_level,
            "status": "Churn Likely" if prediction == 1 else "Customer Retained"
        }

    def _fallback_prediction(self, data):
        score = 0
        if float(data.get("balance", 0)) > 100000: score += 1
        if int(data.get("age", 30)) > 45: score += 1
        if int(data.get("is_active_member", 1)) == 0: score += 1
        prob = min(0.9, score * 0.3 + 0.1)
        pred = 1 if prob >= 0.5 else 0
        return {
            "prediction": pred,
            "probability": round(prob, 4),
            "percentage": round(prob * 100, 2),
            "risk_level": "High" if prob >= 0.6 else "Low",
            "status": "Churn Likely" if pred == 1 else "Customer Retained"
        }

predictor = ChurnPredictor()

def predict_churn(data_dict):
    return predictor.predict(data_dict)
