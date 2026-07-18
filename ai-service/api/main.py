
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd

app = FastAPI(title="Commodity Shortage Prediction API")

model = joblib.load("models/xgboost_shortage_model.pkl")
model_features = joblib.load("models/model_features.pkl")


class PredictionRequest(BaseModel):
    State: str
    Crop: str
    Season: str
    Crop_Area: float
    Crop_Production: float
    Crop_Yield: float
    Avg_rainfall: float


@app.get("/")
def home():
    return {"message": "AI Shortage Prediction API Running"}


@app.post("/predict")
def predict(data: PredictionRequest):

    input_data = {
        "State": data.State,
        "Crop": data.Crop,
        "Season": data.Season,
        "Crop_Area": data.Crop_Area,
        "Crop_Production": data.Crop_Production,
        "Crop_Yield": data.Crop_Yield,
        "Avg_rainfall": data.Avg_rainfall
    }

    df = pd.DataFrame([input_data])

    df = pd.get_dummies(
        df,
        columns=["State", "Crop", "Season"]
    )

    df = df.reindex(
        columns=model_features,
        fill_value=0
    )

    prediction = model.predict(df)[0]

    return {
        "shortage_prediction": int(prediction),
        "risk": "HIGH" if prediction == 1 else "LOW"
    }
