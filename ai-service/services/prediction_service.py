import pandas as pd
import numpy as np
import xgboost as xgb
from pathlib import Path


class PredictionService:

    def __init__(self):
        # -------------------------------------------------
        # BASE DIRECTORY
        # -------------------------------------------------
        base_dir = Path(__file__).resolve().parents[1]

        # -------------------------------------------------
        # LOAD V3 MODEL
        # -------------------------------------------------
        model_path = base_dir / "models" / "xgboost_early_warning_v3.json"
        
        if not model_path.exists():
            raise FileNotFoundError(f"V3 model file not found: {model_path}")

        self.model = xgb.XGBClassifier()
        self.model.load_model(str(model_path))

        # -------------------------------------------------
        # LOAD FEATURE DATASETS (HISTORICAL & CURRENT)
        # -------------------------------------------------
        historical_path = base_dir / "datasets" / "early_warning_training.csv"
        current_path = base_dir / "datasets" / "current_features_2025.csv"

        if not historical_path.exists():
            raise FileNotFoundError(f"Historical dataset not found: {historical_path}")
        if not current_path.exists():
            raise FileNotFoundError(f"Current feature dataset not found: {current_path}")

        self.historical_dataset = pd.read_csv(historical_path)
        self.current_dataset = pd.read_csv(current_path)

        # -------------------------------------------------
        # MODEL FEATURES
        # -------------------------------------------------
        self.feature_columns = [
            "Crop_Area", "Crop_Production", "Crop_Yield",
            "Total_Arrival_Quantity", "Average_Modal_Price",
            "Population", "Disaster_Count", "Total_Deaths",
            "Total_Affected", "Total_Damage_USD",
            "Production_Growth", "Price_Growth", "Arrival_Growth"
        ]

        # -------------------------------------------------
        # EARLY-WARNING THRESHOLD
        # -------------------------------------------------
        # Optimized to 0.20 to maximize shortage recall
        self.warning_threshold = 0.20
        self.medium_threshold = 0.66

    def _get_features_for_prediction(self, crop, state, target_year):
        # -------------------------------------------------
        # DATASET ROUTING LOGIC
        # -------------------------------------------------
        feature_year = target_year - 1

        # Use current feature store for 2026 predictions, otherwise use historical
        if target_year >= 2026:
            dataset_to_use = self.current_dataset
        else:
            dataset_to_use = self.historical_dataset

        matching_rows = dataset_to_use[
            (dataset_to_use["Crop"].astype(str).str.strip().str.lower() == str(crop).strip().lower()) &
            (dataset_to_use["State"].astype(str).str.strip().str.lower() == str(state).strip().lower()) &
            (dataset_to_use["Year"] == feature_year)
        ].copy()

        if matching_rows.empty:
            raise ValueError(
                f"No feature data found for Crop='{crop}', State='{state}', "
                f"Feature Year={feature_year}. Cannot predict shortage for {target_year}."
            )

        row = matching_rows.iloc[0]
        feature_data = {}

        for feature in self.feature_columns:
            value = row[feature]
            # Keep NaNs as floats so XGBoost can handle them natively
            if pd.isna(value):
                feature_data[feature] = float("nan")
            else:
                feature_data[feature] = float(value)

        return feature_data, feature_year

    def predict(self, crop, state, target_year):
        # -------------------------------------------------
        # VALIDATE INPUT
        # -------------------------------------------------
        if not crop: raise ValueError("Crop is required.")
        if not state: raise ValueError("State is required.")

        try:
            target_year = int(target_year)
        except (TypeError, ValueError):
            raise ValueError("Year must be a valid integer.")

        # -------------------------------------------------
        # GET FEATURES
        # -------------------------------------------------
        feature_data, feature_year = self._get_features_for_prediction(
            crop=crop, state=state, target_year=target_year
        )

        # -------------------------------------------------
        # CREATE MODEL INPUT
        # -------------------------------------------------
        input_df = pd.DataFrame([feature_data], columns=self.feature_columns)

        # Replace invalid numeric values with true NaNs
        input_df = input_df.replace([float("inf"), float("-inf")], np.nan)

        # -------------------------------------------------
        # PREDICT PROBABILITY
        # -------------------------------------------------
        probability = float(self.model.predict_proba(input_df)[0][1])

        # -------------------------------------------------
        # EARLY-WARNING DECISION
        # -------------------------------------------------
        shortage_warning = (probability >= self.warning_threshold)

        if probability < self.warning_threshold:
            risk_level = "Low"
        elif probability < self.medium_threshold:
            risk_level = "Medium"
        else:
            risk_level = "High"

        # -------------------------------------------------
        # RETURN RESULT
        # -------------------------------------------------
        return {
            "predicted_shortage_probability": round(probability, 4),
            "predicted_shortage_risk": round(probability * 100, 2),
            "shortage_warning": shortage_warning,
            "risk_level": risk_level,
            "feature_year": feature_year,
            "features_used": feature_data
        }