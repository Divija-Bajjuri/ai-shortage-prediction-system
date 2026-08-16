from services.prediction_service import PredictionService


service = PredictionService()


base_sample = {
    "Crop": "Rice",
    "State": "Punjab",
    "Season": "Kharif",
    "Crop_Area": 30,
    "Crop_Production": 70,
    "Crop_Yield": 2300,
    "Year": 2025,
    "Avg_rainfall": 1.2,
    "Total_Arrival_Quantity": 12000,
    "Average_Modal_Price": 2200,
    "LPG_Consumption_x": 240,
    "Population": 32000000,
    "LPG_Consumption_y": 240,
    "Total_Deaths": 5,
    "Total_Affected": 2000,
    "Total_Damage_USD": 1000000,
    "News_Risk": 40,
    "News_Confidence": 90,
    "Production_Growth": -0.10,
    "Price_Growth": 0.08,
    "Rainfall_Anomaly": -0.30,
    "Disaster_Score": 10,
    "Supply_Score": 55,
    "Market_Pressure": 25
}


scenarios = {

    "Normal": base_sample.copy(),

    "Medium Risk": {
        **base_sample,
        "Crop_Production": 40,
        "Production_Growth": -0.30,
        "Rainfall_Anomaly": -0.60,
        "News_Risk": 70,
        "Disaster_Score": 40,
        "Market_Pressure": 60,
        "Price_Growth": 0.20
    },

    "High Risk": {
        **base_sample,
        "Crop_Production": 20,
        "Production_Growth": -0.50,
        "Rainfall_Anomaly": -0.90,
        "News_Risk": 90,
        "Disaster_Score": 80,
        "Market_Pressure": 90,
        "Price_Growth": 0.40
    }
}


print("\n========================================")
print("RISK SCENARIO TEST")
print("========================================")


for name, data in scenarios.items():

    result = service.predict(data)

    print(f"\n{name}")

    print("----------------------------------------")

    print(
        "Predicted Risk :",
        result["predicted_shortage_risk"]
    )

    print(
        "Risk Level     :",
        result["risk_level"]
    )