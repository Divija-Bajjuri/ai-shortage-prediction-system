from services.explainability_service import ExplainabilityService

service = ExplainabilityService()

sample = {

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

result = service.explain_prediction(sample)

print("\nTop Features Affecting Prediction\n")

for feature in result:
    print(feature)