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
    version="2.2"
)


# -----------------------------------------
# Initialize services
# -----------------------------------------

predictor = PredictionService()

supplier_service = SupplierRecommendationService()


# -----------------------------------------
# Request Model
# -----------------------------------------

class PredictionRequest(BaseModel):

    Crop: str
    State: str
    Season: str

    Crop_Area: float
    Crop_Production: float
    Crop_Yield: float

    Year: int

    Avg_rainfall: float

    Total_Arrival_Quantity: float

    Average_Modal_Price: float

    LPG_Consumption_x: float

    Population: float

    LPG_Consumption_y: float

    Total_Deaths: float

    Total_Affected: float

    Total_Damage_USD: float

    News_Risk: float

    News_Confidence: float

    Production_Growth: float

    Price_Growth: float

    Rainfall_Anomaly: float

    Disaster_Score: float

    Supply_Score: float

    Market_Pressure: float


# -----------------------------------------
# Home Endpoint
# -----------------------------------------

@app.get("/")
def home():

    return {
        "message": "AI Commodity Shortage Prediction API",
        "status": "Running"
    }


# -----------------------------------------
# Prediction Endpoint
# -----------------------------------------

@app.post("/predict")
def predict(request: PredictionRequest):

    # Convert request to dictionary
    input_data = request.dict()

    # -------------------------------------
    # Step 1: XGBoost prediction
    # -------------------------------------

    prediction_result = predictor.predict(
        input_data
    )

    predicted_risk = prediction_result[
        "predicted_shortage_risk"
    ]

    risk_level = prediction_result[
        "risk_level"
    ]

    # -------------------------------------
    # Step 2: Supplier recommendations
    # -------------------------------------

    supplier_recommendations = []

    if predicted_risk >= 30:

        supplier_recommendations = (
            supplier_service.recommend_suppliers(
                crop=request.Crop,
                shortage_state=request.State,
                top_n=3
            )
        )

    # -------------------------------------
    # Step 3: Gemini recommendations
    # -------------------------------------

    llm_recommendations = {}

    try:

        llm_recommendations = (
            LLMRecommendationService.generate(
                input_data,
                predicted_risk
            )
        )

    except Exception as e:

        llm_recommendations = {
            "error": "LLM recommendation unavailable",
            "details": str(e)
        }

    # -------------------------------------
    # Step 4: Final response
    # -------------------------------------

    return {

        "predicted_shortage_risk":
            predicted_risk,

        "risk_level":
            risk_level,

        "supplier_recommendations":
            supplier_recommendations,

        "ai_recommendations":
            llm_recommendations
    }