import joblib
import pandas as pd
from pathlib import Path


class PredictionService:

    def __init__(self):

        self.model = joblib.load(
            Path("models/xgboost_shortage_model.pkl")
        )

    def predict(self, data):

        # Convert input dictionary into DataFrame
        df = pd.DataFrame([data])

        # XGBoost prediction
        prediction = float(
            self.model.predict(df)[0]
        )

        # Determine risk level
        if prediction < 30:

            level = "Low"

        elif prediction < 60:

            level = "Medium"

        else:

            level = "High"

        # Return ONLY ML prediction results
        return {

            "predicted_shortage_risk": round(
                prediction,
                2
            ),

            "risk_level": level
        }