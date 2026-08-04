import joblib
import pandas as pd
from pathlib import Path

from services.llm_recommendation_service import LLMRecommendationService


class PredictionService:

    def __init__(self):

        self.model = joblib.load(
            Path("models/xgboost_shortage_model.pkl")
        )

    def predict(self, data):

        df = pd.DataFrame([data])

        prediction = float(
            self.model.predict(df)[0]
        )

        if prediction < 30:
            level = "Low"

        elif prediction < 60:
            level = "Medium"

        else:
            level = "High"

        llm = LLMRecommendationService.generate(
            data,
            prediction
        )

        return {

            "predicted_shortage_risk": round(
                prediction,
                2
            ),

            "risk_level": level,

            "summary": llm["summary"],

            "main_reasons": llm["main_reasons"],

            "recommendations": llm["recommendations"],

            "government_actions": llm["government_actions"]
        }