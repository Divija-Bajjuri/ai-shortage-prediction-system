from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import joblib
import os

from services.weather_service import get_weather
from services.risk_engine import adjust_risk

app = FastAPI(
    title="AI Shortage Prediction API",
    description="Microservice for predicting essential commodity shortages across Indian states.",
    version="1.0.0"
)

# -------------------------------
# Load ML Model
# -------------------------------

model = None
model_features = None


@app.on_event("startup")
def load_model_assets():
    global model, model_features

    model_path = "models/xgboost_shortage_model.pkl"
    features_path = "models/model_features.pkl"

    if not os.path.exists(model_path):
        raise RuntimeError("Model not found.")

    if not os.path.exists(features_path):
        raise RuntimeError("Feature schema not found.")

    model = joblib.load(model_path)
    model_features = joblib.load(features_path)

    print("✅ Model loaded successfully")


# -------------------------------
# Request Schema
# -------------------------------

class ShortagePredictionRequest(BaseModel):
    Crop: str
    State: str
    Season: str
    Crop_Area: float
    Crop_Production: float
    Crop_Yield: float
    Avg_rainfall: float
    Disaster_Count: float = 0.0
    Total_Deaths: float = 0.0
    Total_Affected: float = 0.0
    Total_Damage_USD: float = 0.0
    Population: float
    LPG_Consumption: float


# -------------------------------
# Health Check
# -------------------------------

@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "AI Commodity Shortage Prediction API"
    }


# -------------------------------
# Prediction Endpoint
# -------------------------------

@app.post("/predict")
def predict_shortage(payload: ShortagePredictionRequest):

    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded.")

    try:

        # -----------------------
        # Convert request to dataframe
        # -----------------------

        data_dict = payload.dict()

        # -----------------------
        # Fetch Live Weather
        # -----------------------

        weather = get_weather(payload.State)

        if weather["success"]:
            data_dict["Avg_rainfall"] = weather["rainfall"]

        # -----------------------
        # Engineered Features
        # -----------------------

        data_dict["Production_Per_Capita"] = (
            data_dict["Crop_Production"] /
            (data_dict["Population"] + 1e-5)
        )

        data_dict["Yield_Per_Area"] = (
            data_dict["Crop_Yield"] /
            (data_dict["Crop_Area"] + 1e-5)
        )

        data_dict["Supply_to_Rainfall_Ratio"] = (
            data_dict["Crop_Production"] /
            (data_dict["Avg_rainfall"] + 1e-5)
        )

        # -----------------------
        # Convert to dataframe
        # -----------------------

        input_df = pd.DataFrame([data_dict])

        # -----------------------
        # One Hot Encoding
        # -----------------------

        input_encoded = pd.get_dummies(
            input_df,
            columns=["Crop", "State", "Season"]
        )

        # -----------------------
        # Align Features
        # -----------------------

        input_aligned = input_encoded.reindex(
            columns=model_features,
            fill_value=0
        )

        # -----------------------
        # ML Prediction
        # -----------------------

        prediction = int(model.predict(input_aligned)[0])

        probability = float(
            model.predict_proba(input_aligned)[0][1]
        )

        # -----------------------
        # Risk Engine
        # -----------------------

        adjusted = adjust_risk(
            probability,
            weather
        )

        # -----------------------
        # Response
        # -----------------------

        return {

            "crop": payload.Crop,

            "state": payload.State,

            "weather": weather,

            "ml_prediction": {
                "probability": round(probability, 4),
                "shortage": bool(prediction)
            },

            "adjusted_prediction": {
                "probability": round(
                    adjusted["adjusted_probability"],
                    4
                ),
                "risk_level": adjusted["risk_level"]
            },

            "reasons": adjusted["reasons"]

        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )