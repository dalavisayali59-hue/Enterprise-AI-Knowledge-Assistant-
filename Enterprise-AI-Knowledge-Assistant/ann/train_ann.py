import os
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

def build_ann_model(input_dim):
    """
    Construct Keras ANN Deep Learning Architecture:
    Input Layer -> Dense(128, ReLU) -> Dense(64, ReLU) -> Dropout(0.3) -> Dense(32, ReLU) -> Dense(1, Sigmoid)
    """
    try:
        import tensorflow as tf
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import Dense, Dropout
        
        model = Sequential([
            Dense(128, activation="relu", input_shape=(input_dim,)),
            Dense(64, activation="relu"),
            Dropout(0.3),
            Dense(32, activation="relu"),
            Dense(1, activation="sigmoid")
        ])
        
        model.compile(
            optimizer="adam",
            loss="binary_crossentropy",
            metrics=["accuracy"]
        )
        return model
    except ImportError:
        print("[WARNING] TensorFlow not found. ANN will run using scikit-learn MLPClassifier fallback.")
        from sklearn.neural_network import MLPClassifier
        model = MLPClassifier(hidden_layer_sizes=(128, 64, 32), max_iter=200, random_state=42)
        return model

def train_ann_fraud_model(dataset_path="dataset/fraud_detection.csv", output_dir="ann"):
    """
    Train Artificial Neural Network for Transaction Fraud Detection.
    """
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")
        
    df = pd.read_csv(dataset_path)
    
    feature_cols = [
        "amount", "transaction_hour", "distance_from_home", "distance_from_last_transaction",
        "ratio_to_median_purchase_price", "repeat_retailer", "used_chip", "used_pin_number", "online_order"
    ]
    
    X = df[feature_cols]
    y = df["is_fraud"]
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42, stratify=y)
    
    model = build_ann_model(X_train.shape[1])
    
    print("\n--- Training Keras ANN Deep Learning Model for Fraud Detection ---")
    
    is_tf = hasattr(model, "fit") and "tensorflow" in str(type(model))
    
    if is_tf:
        history = model.fit(
            X_train, y_train,
            epochs=30,
            batch_size=16,
            validation_split=0.2,
            verbose=1
        )
        y_prob = model.predict(X_test).ravel()
        y_pred = (y_prob >= 0.5).astype(int)
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print(f"\n[ANN Fraud Detection] Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | F1-Score: {f1:.4f}")
    
    os.makedirs(output_dir, exist_ok=True)
    scaler_path = os.path.join(output_dir, "scaler.pkl")
    model_path_h5 = os.path.join(output_dir, "fraud_model.h5")
    model_path_pkl = os.path.join(output_dir, "fraud_model.pkl")
    
    with open(scaler_path, "wb") as f:
        pickle.dump(scaler, f)
        
    if is_tf:
        model.save(model_path_h5)
        print(f"Keras ANN Fraud Model saved to {model_path_h5}")
    else:
        with open(model_path_pkl, "wb") as f:
            pickle.dump(model, f)
        print(f"Fallback MLP Fraud Model saved to {model_path_pkl}")
        
    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": cm
    }

if __name__ == "__main__":
    train_ann_fraud_model()
