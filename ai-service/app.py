from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
import joblib
import os

app = FastAPI(
    title="AI Shortage Prediction API",
    description="Microservice for predicting essential commodity shortages across Indian states.",
    version="1.0.0"
)

# Global variables for model assets
model = None
model_features = None

@app.on_event("startup")
def load_model_assets():
    global model, model_features
    model_path = "models/xgboost_shortage_model.pkl"
    features_path = "models/model_features.pkl"
    
    if not os.path.exists(model_path) or not os.path.exists(features_path):
        raise RuntimeError("Model or feature schema missing in 'models/' directory. Train the model first.")
        
    model = joblib.load(model_path)
    model_features = joblib.load(features_path)
    print("✅ Model engine and feature schema loaded successfully.")

# Input Schema Validation via Pydantic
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

@app.get("/")
def health_check():
    return {"status": "online", "service": "AI Commodity Shortage Prediction API"}

@app.post("/predict")
def predict_shortage(payload: ShortagePredictionRequest):
    if model is None or model_features is None:
        raise HTTPException(status_code=500, detail="Model assets not loaded.")

    try:
        # Convert Pydantic request to DataFrame
        data_dict = payload.dict()
        
        # Calculate engineered ratios matching feature engineering logic
        data_dict['Production_Per_Capita'] = data_dict['Crop_Production'] / (data_dict['Population'] + 1e-5)
        data_dict['Yield_Per_Area'] = data_dict['Crop_Yield'] / (data_dict['Crop_Area'] + 1e-5)

        input_df = pd.DataFrame([data_dict])
        
        # Apply one-hot encoding on categorical inputs
        input_encoded = pd.get_dummies(input_df, columns=['Crop', 'State', 'Season'])
        
        # Reindex to match exact feature structure expected by model_features.pkl
        # Missing columns become 0s
        input_aligned = input_encoded.reindex(columns=model_features, fill_value=0)
        
        # Run prediction
        prediction = int(model.predict(input_aligned)[0])
        probabilities = model.predict_proba(input_aligned)[0]
        shortage_probability = float(probabilities[1])

        return {
            "crop": payload.Crop,
            "state": payload.State,
            "season": payload.Season,
            "shortage_predicted": bool(prediction == 1),
            "shortage_probability": round(shortage_probability, 4),
            "risk_level": "HIGH" if shortage_probability >= 0.7 else ("MEDIUM" if shortage_probability >= 0.4 else "LOW")
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")