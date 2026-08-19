import joblib
import pandas as pd
from pathlib import Path


class PredictionService:

    def __init__(self):

        base_dir = Path(__file__).resolve().parents[1]

        model_path = (
            base_dir
            / "models"
            / "early_warning_xgboost.pkl"
        )

        if not model_path.exists():
            raise FileNotFoundError(
                f"Model file not found: {model_path}"
            )

        self.model = joblib.load(model_path)

        self.feature_columns = [
            "Crop",
            "State",
            "Year",
            "Crop_Area",
            "Crop_Production",
            "Crop_Yield",
            "Total_Arrival_Quantity",
            "Average_Modal_Price",
            "Population",
            "Disaster_Count",
            "Total_Deaths",
            "Total_Affected",
            "Total_Damage_USD",
            "Production_Growth",
            "Price_Growth",
            "Arrival_Growth"
        ]

        self.low_threshold = 0.33
        self.medium_threshold = 0.66


    def predict(self, data):

        # -------------------------------------------------
        # 1. Validate required features
        # -------------------------------------------------

        missing_features = [
            feature
            for feature in self.feature_columns
            if feature not in data
        ]

        if missing_features:

            raise ValueError(
                "Missing required model features: "
                + ", ".join(missing_features)
            )


        # -------------------------------------------------
        # 2. Create DataFrame
        # -------------------------------------------------

        input_data = {
            feature: data[feature]
            for feature in self.feature_columns
        }

        df = pd.DataFrame([input_data])


        # -------------------------------------------------
        # 3. Replace infinity values
        # -------------------------------------------------

        df = df.replace(
            [float("inf"), float("-inf")],
            float("nan")
        )


        # -------------------------------------------------
        # 4. Predict shortage probability
        # -------------------------------------------------

        probability = float(
            self.model.predict_proba(df)[0][1]
        )


        # -------------------------------------------------
        # 5. Determine risk level
        # -------------------------------------------------

        if probability < self.low_threshold:

            risk_level = "Low"

        elif probability < self.medium_threshold:

            risk_level = "Medium"

        else:

            risk_level = "High"


        # -------------------------------------------------
        # 6. Determine warning
        # -------------------------------------------------

        shortage_warning = probability >= self.low_threshold


        # -------------------------------------------------
        # 7. Return result
        # -------------------------------------------------

        return {

            "predicted_shortage_probability":
                round(probability, 4),

            "predicted_shortage_risk":
                round(probability * 100, 2),

            "shortage_warning":
                shortage_warning,

            "risk_level":
                risk_level
        }