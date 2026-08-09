import os
import pickle
import numpy as np

def build_artifacts():
    os.makedirs("ml", exist_ok=True)
    os.makedirs("ann", exist_ok=True)
    
    # 1. Build Dummy/Baseline Scaler for ML
    from ml.preprocessing import Preprocessor
    import pandas as pd
    
    churn_df = pd.read_csv("dataset/customer_churn.csv")
    preprocessor = Preprocessor()
    X_scaled, y = preprocessor.fit_transform_churn(churn_df)
    
    # Simple Random Forest classifier equivalent
    from sklearn.ensemble import RandomForestClassifier
    rf = RandomForestClassifier(n_estimators=50, random_state=42)
    rf.fit(X_scaled, y)
    
    with open("ml/model.pkl", "wb") as f:
        pickle.dump(rf, f)
    with open("ml/scaler.pkl", "wb") as f:
        pickle.dump(preprocessor.scaler, f)
        
    print("ML artifacts built: ml/model.pkl and ml/scaler.pkl")

    # 2. Build ANN Model for Fraud Detection
    from sklearn.preprocessing import StandardScaler
    fraud_df = pd.read_csv("dataset/fraud_detection.csv")
    feature_cols = [
        "amount", "transaction_hour", "distance_from_home", "distance_from_last_transaction",
        "ratio_to_median_purchase_price", "repeat_retailer", "used_chip", "used_pin_number", "online_order"
    ]
    X_f = fraud_df[feature_cols]
    y_f = fraud_df["is_fraud"]
    
    scaler_f = StandardScaler()
    X_f_scaled = scaler_f.fit_transform(X_f)
    
    try:
        import tensorflow as tf
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import Dense, Dropout
        
        ann = Sequential([
            Dense(128, activation="relu", input_shape=(9,)),
            Dense(64, activation="relu"),
            Dropout(0.3),
            Dense(32, activation="relu"),
            Dense(1, activation="sigmoid")
        ])
        ann.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
        ann.fit(X_f_scaled, y_f, epochs=5, batch_size=16, verbose=0)
        ann.save("ann/fraud_model.h5")
        print("Keras ANN artifact built: ann/fraud_model.h5")
    except Exception as e:
        print(f"TensorFlow build note: {e}. Building MLP fallback.")
        from sklearn.neural_network import MLPClassifier
        mlp = MLPClassifier(hidden_layer_sizes=(128, 64, 32), max_iter=50, random_state=42)
        mlp.fit(X_f_scaled, y_f)
        with open("ann/fraud_model.pkl", "wb") as f:
            pickle.dump(mlp, f)
            
    with open("ann/scaler.pkl", "wb") as f:
        pickle.dump(scaler_f, f)
        
    print("ANN artifacts built: ann/scaler.pkl")

if __name__ == "__main__":
    build_artifacts()
