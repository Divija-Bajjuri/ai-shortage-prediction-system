import joblib
import pandas as pd
import shap
from pathlib import Path


class ExplainabilityService:

    def __init__(self):

        model_path = Path("models/xgboost_shortage_model.pkl")

        self.model = joblib.load(model_path)

        # Extract trained XGBoost model from pipeline
        self.xgb_model = self.model.named_steps["model"]

        # Extract preprocessing pipeline
        self.preprocessor = self.model.named_steps["preprocessor"]

    def explain_prediction(self, data: dict):

        # Convert input to dataframe
        df = pd.DataFrame([data])

        # Apply preprocessing
        transformed = self.preprocessor.transform(df)

        # Feature names after preprocessing
        feature_names = self.preprocessor.get_feature_names_out()

        # SHAP Explainer
        explainer = shap.TreeExplainer(self.xgb_model)

        shap_values = explainer.shap_values(transformed)

        importance = pd.DataFrame({
            "Feature": feature_names,
            "Impact": shap_values[0]
        })

        importance["AbsImpact"] = importance["Impact"].abs()

        importance = importance.sort_values(
            "AbsImpact",
            ascending=False
        )

        top_features = []

        for _, row in importance.head(10).iterrows():

            direction = "Increased Risk"

            if row["Impact"] < 0:
                direction = "Reduced Risk"

            top_features.append({

                "feature": row["Feature"],

                "impact": round(float(row["Impact"]), 3),

                "direction": direction

            })

        return top_features