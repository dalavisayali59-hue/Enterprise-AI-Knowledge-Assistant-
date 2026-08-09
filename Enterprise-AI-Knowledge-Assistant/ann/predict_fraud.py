import os
import pickle
import numpy as np
import pandas as pd

class FraudPredictor:
    """Inference engine for ANN Deep Learning Fraud Detection."""
    def __init__(self, model_path="ann/fraud_model.h5", scaler_path="ann/scaler.pkl"):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.scaler = None
        self.feature_cols = [
            "amount", "transaction_hour", "distance_from_home", "distance_from_last_transaction",
            "ratio_to_median_purchase_price", "repeat_retailer", "used_chip", "used_pin_number", "online_order"
        ]
        self.load_artifacts()

    def load_artifacts(self):
        """Load Keras ANN model or PKL fallback, along with feature scaler."""
        if os.path.exists(self.scaler_path):
            with open(self.scaler_path, "rb") as f:
                self.scaler = pickle.load(f)

        if os.path.exists(self.model_path):
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(self.model_path)
            except Exception as e:
                print(f"[INFO] Could not load Keras h5 model: {e}")
                
        pkl_path = "ann/fraud_model.pkl"
        if self.model is None and os.path.exists(pkl_path):
            with open(pkl_path, "rb") as f:
                self.model = pickle.load(f)

    def predict(self, input_data):
        """
        Run ANN fraud detection inference on transaction payload.
        """
        if self.model is None or self.scaler is None:
            self.load_artifacts()
            if self.model is None:
                return self._fallback_fraud_check(input_data)

        # Prepare vector
        row = [
            float(input_data.get("amount", 0.0)),
            int(input_data.get("transaction_hour", 12)),
            float(input_data.get("distance_from_home", 0.0)),
            float(input_data.get("distance_from_last_transaction", 0.0)),
            float(input_data.get("ratio_to_median_purchase_price", 1.0)),
            int(input_data.get("repeat_retailer", 1)),
            int(input_data.get("used_chip", 1)),
            int(input_data.get("used_pin_number", 0)),
            int(input_data.get("online_order", 0))
        ]
        
        df = pd.DataFrame([row], columns=self.feature_cols)
        X_scaled = self.scaler.transform(df)
        
        if hasattr(self.model, "predict"):
            res = self.model.predict(X_scaled)
            probability = float(res[0][0]) if isinstance(res, np.ndarray) and res.ndim > 1 else float(res[0])
        elif hasattr(self.model, "predict_proba"):
            probability = float(self.model.predict_proba(X_scaled)[0][1])
        else:
            probability = 0.0

        prediction = 1 if probability >= 0.5 else 0
        risk = "Critical" if probability >= 0.8 else ("High" if probability >= 0.5 else ("Medium" if probability >= 0.2 else "Low"))
        
        return {
            "prediction": prediction,
            "probability": round(probability, 4),
            "percentage": round(probability * 100, 2),
            "risk_level": risk,
            "status": "FRAUD DETECTED" if prediction == 1 else "LEGITIMATE TRANSACTION"
        }

    def _fallback_fraud_check(self, data):
        amt = float(data.get("amount", 0))
        dist = float(data.get("distance_from_home", 0))
        ratio = float(data.get("ratio_to_median_purchase_price", 1))
        
        score = 0.0
        if amt > 500: score += 0.4
        if dist > 50: score += 0.3
        if ratio > 5: score += 0.3
        
        prob = min(0.99, score)
        pred = 1 if prob >= 0.5 else 0
        return {
            "prediction": pred,
            "probability": round(prob, 4),
            "percentage": round(prob * 100, 2),
            "risk_level": "High" if pred == 1 else "Low",
            "status": "FRAUD DETECTED" if pred == 1 else "LEGITIMATE TRANSACTION"
        }

predictor = FraudPredictor()

def predict_fraud(data_dict):
    return predictor.predict(data_dict)
