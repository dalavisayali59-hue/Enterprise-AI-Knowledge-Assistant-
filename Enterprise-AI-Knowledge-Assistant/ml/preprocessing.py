import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler

class Preprocessor:
    """
    Data preprocessing pipeline for tabular Customer Churn features.
    """
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_columns = [
            "CreditScore", "Geography_Germany", "Geography_Spain", "Geography_Seattle", "Gender_Male",
            "Age", "Tenure", "Balance", "NumOfProducts", "HasCrCard", "IsActiveMember", "EstimatedSalary"
        ]

    def fit_transform_churn(self, df):
        """Preprocess training dataset for Customer Churn."""
        df_processed = df.copy()
        
        # One-Hot Encoding categorical fields
        df_processed = pd.get_dummies(df_processed, columns=["Geography", "Gender"], drop_first=False)
        
        # Ensure all expected columns are present
        for col in self.feature_columns:
            if col not in df_processed.columns:
                df_processed[col] = 0
                
        X = df_processed[self.feature_columns]
        y = df_processed["Exited"] if "Exited" in df_processed.columns else None
        
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, y

    def transform_single_input(self, data_dict):
        """Preprocess a single JSON input dictionary for churn inference."""
        df = pd.DataFrame([data_dict])
        
        # Categorical transformations
        geography = data_dict.get("geography", "France")
        gender = data_dict.get("gender", "Male")
        
        df["Geography_Germany"] = 1 if geography.lower() == "germany" else 0
        df["Geography_Spain"] = 1 if geography.lower() == "spain" else 0
        df["Geography_Seattle"] = 1 if geography.lower() == "seattle" else 0
        df["Gender_Male"] = 1 if gender.lower() == "male" else 0
        
        # Standardize column naming
        df["CreditScore"] = float(data_dict.get("credit_score", 600))
        df["Age"] = int(data_dict.get("age", 40))
        df["Tenure"] = int(data_dict.get("tenure", 3))
        df["Balance"] = float(data_dict.get("balance", 0.0))
        df["NumOfProducts"] = int(data_dict.get("num_of_products", 1))
        df["HasCrCard"] = int(data_dict.get("has_cr_card", 1))
        df["IsActiveMember"] = int(data_dict.get("is_active_member", 1))
        df["EstimatedSalary"] = float(data_dict.get("estimated_salary", 50000.0))
        
        X = df[self.feature_columns]
        return self.scaler.transform(X)
