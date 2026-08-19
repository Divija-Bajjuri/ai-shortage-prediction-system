from fastapi import FastAPI
from pydantic import BaseModel

from services.prediction_service import PredictionService

from services.supplier_recommendation_service import (
    SupplierRecommendationService
)

from services.llm_recommendation_service import (
    LLMRecommendationService
)


app = FastAPI(
    title="AI Commodity Shortage Prediction API",
    version="3.0"
)

predictor = PredictionService()
supplier_service = SupplierRecommendationService()


class PredictionRequest(BaseModel):

    Crop: str
    State: str
    Year: int

    Crop_Area: float
    Crop_Production: float
    Crop_Yield: float

    Total_Arrival_Quantity: float
    Average_Modal_Price: float

    Population: float

    Disaster_Count: float
    Total_Deaths: float
    Total_Affected: float
    Total_Damage_USD: float

    Production_Growth: float
    Price_Growth: float
    Arrival_Growth: float


@app.get("/")
def home():

    return {
        "message": "AI Commodity Shortage Prediction API",
        "status": "Running",
        "model": "early_warning_xgboost"
    }


@app.post("/predict")
def predict(request: PredictionRequest):

    input_data = request.model_dump()

    prediction_result = predictor.predict(
        input_data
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

    return {

        "commodity": request.Crop,

        "state": request.State,

        "year": request.Year,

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