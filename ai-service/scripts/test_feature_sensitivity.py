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


def test_feature(feature, values):

    print(f"\n========== {feature} ==========")

    for value in values:

        sample = base_sample.copy()
        sample[feature] = value

        result = service.predict(sample)

        print(
            f"{feature} = {value:<10} "
            f"Risk = {result['predicted_shortage_risk']:<8} "
            f"Level = {result['risk_level']}"
        )


print("\n========================================")
print("FEATURE SENSITIVITY TEST")
print("========================================")


test_feature(
    "Crop_Production",
    [100, 70, 50, 30, 10]
)

test_feature(
    "Market_Pressure",
    [10, 25, 40, 60, 80, 100]
)

test_feature(
    "News_Risk",
    [0, 20, 40, 60, 80, 100]
)

test_feature(
    "Disaster_Score",
    [0, 20, 40, 60, 80, 100]
)

test_feature(
    "Rainfall_Anomaly",
    [0, -0.2, -0.4, -0.6, -0.8, -1.0]
)

test_feature(
    "Production_Growth",
    [0.2, 0, -0.2, -0.4, -0.6]
)