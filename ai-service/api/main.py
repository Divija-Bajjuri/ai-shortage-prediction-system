import os
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="National Essential Commodity Early Warning & Shortage Prediction System",
    version="1.0"
)

# Request Schema
class ShortageRequest(BaseModel):
    state: str
    commodity: str
    weather_risk_score: float = 0.0  # Scale 0 to 100

def get_news_risk(state: str, commodity: str):
    """Fetch pre-aggregated news risk from datasets/state_commodity_risk.csv."""
    risk_csv = "datasets/state_commodity_risk.csv"
    if not os.path.exists(risk_csv):
        return {"news_risk_score": 0.0, "risk_level": "LOW", "total_events": 0}

    df = pd.read_csv(risk_csv)
    
    # Try exact match first
    match = df[(df["state"].str.lower() == state.lower()) & (df["commodity"].str.lower() == commodity.lower())]
    
    # Fallback to Pan-India if specific state match isn't found
    if match.empty:
        match = df[(df["state"] == "Pan-India") & (df["commodity"].str.lower() == commodity.lower())]

    if not match.empty:
        row = match.iloc[0]
        return {
            "news_risk_score": float(row["news_risk_score"]),
            "risk_level": str(row["risk_level"]),
            "total_events": int(row["total_events"])
        }
    
    return {"news_risk_score": 0.0, "risk_level": "LOW", "total_events": 0}

def generate_recommendations(composite_score: float, commodity: str, state: str):
    """Generate proactive policy and supply chain recommendations."""
    actions = []
    
    if composite_score >= 70:
        actions.append(f"🚨 CRITICAL: Enable emergency price stabilization buffers for {commodity} in {state}.")
        actions.append(f"🚛 Reroute interstate freight reserves to prevent retail supply depletion.")
        actions.append(f"📊 Mandate daily inventory reporting across regional distribution hubs.")
    elif composite_score >= 40:
        actions.append(f"⚠️ WARNING: Monitor wholesale market arrivals for {commodity} closely.")
        actions.append(f"📦 Pre-position secondary stocks at state warehousing centers.")
    else:
        actions.append(f"✅ NORMAL: Supply chain metrics for {commodity} operate within baseline thresholds.")
        
    return actions

@app.get("/")
def root():
    return {"message": "AI Shortage Prediction System API is active."}

@app.post("/predict")
def predict_shortage(request: ShortageRequest):
    # 1. Fetch News Risk Intelligence
    news_info = get_news_risk(request.state, request.commodity)
    news_score = news_info["news_risk_score"]

    # 2. Simulated ML Baseline Prediction Score (0-100 scale)
    base_ml_score = 30.0  

    # 3. Calculate Composite Shortage Index (Weighted: 40% ML, 30% News, 30% Weather)
    composite_index = (base_ml_score * 0.40) + (news_score * 0.30) + (request.weather_risk_score * 0.30)
    composite_index = round(min(composite_index, 100.0), 2)

    # 4. Determine Composite Risk Level
    if composite_index >= 70:
        overall_status = "HIGH RISK"
    elif composite_index >= 40:
        overall_status = "MEDIUM RISK"
    else:
        overall_status = "LOW RISK"

    # 5. Generate Proactive Actions
    recommended_actions = generate_recommendations(composite_index, request.commodity, request.state)

    return {
        "state": request.state,
        "commodity": request.commodity,
        "composite_shortage_index": composite_index,
        "overall_status": overall_status,
        "breakdown": {
            "ml_baseline_score": base_ml_score,
            "news_risk_score": news_score,
            "weather_risk_score": request.weather_risk_score,
            "news_events_detected": news_info["total_events"]
        },
        "recommended_actions": recommended_actions
    }