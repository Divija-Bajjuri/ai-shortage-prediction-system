from fastapi import FastAPI
from pydantic import BaseModel
from services.prediction_service import PredictionService

app = FastAPI(
    title="AI Commodity Shortage Prediction API",
    version="2.0"
)

predictor = PredictionService()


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


@app.get("/")
def home():

    return {
        "message": "AI Commodity Shortage Prediction API",
        "status": "Running"
    }


@app.post("/predict")
def predict(request: PredictionRequest):

    result = predictor.predict(request.dict())

    return result