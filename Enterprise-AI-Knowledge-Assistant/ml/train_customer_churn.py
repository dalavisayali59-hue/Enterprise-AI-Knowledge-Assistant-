import os
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_score, roc_auc_score, confusion_matrix
from ml.preprocessing import Preprocessor

def train_churn_model(dataset_path="dataset/customer_churn.csv", output_dir="ml"):
    """
    Train multiple classification models on customer churn data, evaluate performance,
    and save the best performing model (Random Forest / Gradient Boosting) to model.pkl.
    """
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")
        
    df = pd.read_csv(dataset_path)
    
    preprocessor = Preprocessor()
    X_scaled, y = preprocessor.fit_transform_churn(df)
    
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42, stratify=y)
    
    models = {
        "Logistic Regression": LogisticRegression(random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, random_state=42)
    }
    
    results = {}
    best_model_name = None
    best_f1 = -1
    best_model_obj = None
    
    print("\n--- Training Machine Learning Models for Customer Churn ---")
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        cm = confusion_matrix(y_test, y_pred).tolist()
        try:
            auc = roc_auc_score(y_test, y_prob)
        except Exception:
            auc = 0.5
            
        results[name] = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(auc, 4),
            "confusion_matrix": cm
        }
        
        print(f"[{name}] Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | F1: {f1:.4f} | ROC-AUC: {auc:.4f}")
        
        if f1 > best_f1 or best_model_name is None:
            best_f1 = f1
            best_model_name = name
            best_model_obj = model

    os.makedirs(output_dir, exist_ok=True)
    model_save_path = os.path.join(output_dir, "model.pkl")
    scaler_save_path = os.path.join(output_dir, "scaler.pkl")
    
    with open(model_save_path, "wb") as f:
        pickle.dump(best_model_obj, f)
        
    with open(scaler_save_path, "wb") as f:
        pickle.dump(preprocessor.scaler, f)
        
    print(f"\nBest Model: '{best_model_name}' saved to {model_save_path}")
    return results

if __name__ == "__main__":
    train_churn_model()
