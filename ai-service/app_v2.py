from fastapi import FastAPI
from pydantic import BaseModel

from services.prediction_service import PredictionService

from services.supplier_recommendation_service import (
    SupplierRecommendationService
)

from services.llm_recommendation_service import (
    LLMRecommendationService
)


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="AI Commodity Shortage Prediction API",
    version="4.0"
)


# =========================================================
# SERVICES
# =========================================================

predictor = PredictionService()

supplier_service = SupplierRecommendationService()


# =========================================================
# REQUEST MODEL
# =========================================================

class PredictionRequest(BaseModel):

    Crop: str
    State: str
    Year: int


# =========================================================
# HOME ENDPOINT
# =========================================================

@app.get("/")
def home():

    return {
        "message": "AI Commodity Shortage Prediction API",
        "status": "Running",
        "model": "xgboost_early_warning_v3",
        "warning_threshold": 0.30
    }


# =========================================================
# PREDICTION ENDPOINT
# =========================================================

@app.post("/predict")
def predict(request: PredictionRequest):

    # -----------------------------------------------------
    # 1. RUN ML PREDICTION
    # -----------------------------------------------------

    prediction_result = predictor.predict(
        crop=request.Crop,
        state=request.State,
        target_year=request.Year
    )

    predicted_probability = prediction_result[
        "predicted_shortage_probability"
    ]

    predicted_risk = prediction_result[
        "predicted_shortage_risk"
    ]

    shortage_warning = prediction_result[
        "shortage_warning"
    ]

    risk_level = prediction_result[
        "risk_level"
    ]

    feature_year = prediction_result[
        "feature_year"
    ]

    features_used = prediction_result[
        "features_used"
    ]


    # -----------------------------------------------------
    # 2. SUPPLIER RECOMMENDATIONS
    # -----------------------------------------------------

    supplier_recommendations = []

    if shortage_warning:

        try:

            supplier_recommendations = (
                supplier_service.recommend_suppliers(
                    crop=request.Crop,
                    shortage_state=request.State,
                    top_n=3
                )
            )

        except Exception as e:

            supplier_recommendations = [
                {
                    "error":
                        "Supplier recommendation unavailable",

                    "details":
                        str(e)
                }
            ]


    # -----------------------------------------------------
    # 3. PREPARE DATA FOR AI RECOMMENDATIONS
    # -----------------------------------------------------

    input_data = {

        "Crop": request.Crop,

        "State": request.State,

        "Year": request.Year,

        "Feature_Year": feature_year,

        **features_used
    }


    # -----------------------------------------------------
    # 4. GEMINI / LLM RECOMMENDATIONS
    # -----------------------------------------------------

    llm_recommendations = {}

    try:

        llm_recommendations = (
            LLMRecommendationService.generate(

                input_data=input_data,

                prediction=predicted_probability,

                supplier_recommendations=
                    supplier_recommendations
            )
        )

    except Exception as e:

        llm_recommendations = {

            "error":
                "LLM recommendation unavailable",

            "details":
                str(e)
        }


    # -----------------------------------------------------
    # 5. FINAL RESPONSE
    # -----------------------------------------------------

    return {

        "commodity":
            request.Crop,

        "state":
            request.State,

        "year":
            request.Year,

        "feature_year_used":
            feature_year,

        "predicted_shortage_probability":
            predicted_probability,

        "predicted_shortage_risk":
            predicted_risk,

        "shortage_warning":
            shortage_warning,

        "risk_level":
            risk_level,

        "supplier_recommendations":
            supplier_recommendations,

        "ai_recommendations":
            llm_recommendations
    }