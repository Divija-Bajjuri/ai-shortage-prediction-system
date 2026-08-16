from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import uvicorn
import os

app = FastAPI(
    title="AI Shortage Prediction API", 
    description="Early warning system for agricultural shortages",
    version="1.0"
)

# 1. Load the tuned XGBoost pipeline
MODEL_PATH = "models/early_warning_xgboost.pkl"
try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("✅ Model loaded successfully.")
    else:
        model = None
        print(f"⚠️ Warning: Model not found at {MODEL_PATH}")
except Exception as e:
    model = None
    print(f"❌ Error loading model: {e}")

# 2. Define the input data schema
class PredictionRequest(BaseModel):
    Crop: str
    State: str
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

# 3. Health check endpoint
@app.get("/")
def health_check():
    return {
        "status": "active", 
        "model_loaded": model is not None,
        "message": "AI Shortage Prediction Service is running."
    }

# 4. Prediction endpoint
@app.post("/predict")
def predict_shortage(request: PredictionRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="Model is not loaded on the server.")
    
    try:
        # Convert incoming JSON payload to a Pandas DataFrame
        input_data = pd.DataFrame([request.dict()])
        
        # Get binary prediction and probability
        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1] # Probability of class 1 (Shortage)
        
        return {
            "shortage_warning": bool(prediction),
            "shortage_probability": round(float(probability), 4),
            "risk_level": "High" if probability > 0.6 else "Medium" if probability > 0.4 else "Low"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

if __name__ == "__main__":
    # Run the server on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)