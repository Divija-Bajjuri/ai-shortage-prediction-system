import pandas as pd

from services.feature_engineering_service import FeatureEngineeringService


print("=" * 60)
print("Loading Dataset")
print("=" * 60)

df = pd.read_csv("datasets/final_ml_dataset.csv")

print("Rows:", len(df))


# -------------------------
# Convert numeric columns
# -------------------------

numeric_columns = [
    "Crop_Area",
    "Crop_Production",
    "Crop_Yield",
    "Avg_rainfall",
    "Total_Arrival_Quantity",
    "Average_Modal_Price",
    "Population",
    "LPG_Consumption_x",
    "Total_Deaths",
    "Total_Affected",
    "Total_Damage_USD",
    "News_Risk",
    "News_Confidence"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)


# -------------------------
# Feature Engineering
# -------------------------

print("Calculating Production Growth...")
df = FeatureEngineeringService.calculate_production_growth(df)

print("Calculating Price Growth...")
df = FeatureEngineeringService.calculate_price_growth(df)

print("Calculating Rainfall Anomaly...")
df = FeatureEngineeringService.calculate_rainfall_anomaly(df)

print("Calculating Disaster Score...")
df = FeatureEngineeringService.calculate_disaster_score(df)

print("Calculating Supply Score...")
df = FeatureEngineeringService.calculate_supply_score(df)

print("Calculating Market Pressure...")
df = FeatureEngineeringService.calculate_market_pressure(df)


# -------------------------
# Create Target Variable
# -------------------------

print("Creating Shortage Risk...")

df["Shortage_Risk"] = (
    df["News_Risk"] * 0.35 +
    df["Disaster_Score"] * 0.25 +
    df["Market_Pressure"] * 0.20 +
    (100 - df["Crop_Production"]) * 0.20
)

df["Shortage_Risk"] = df["Shortage_Risk"].clip(0, 100)


# -------------------------
# Save
# -------------------------

df.to_csv(
    "datasets/final_ml_features.csv",
    index=False
)

print("\nSUCCESS")
print("Saved datasets/final_ml_features.csv")

print("\nFinal Columns")

for c in df.columns:
    print(c)