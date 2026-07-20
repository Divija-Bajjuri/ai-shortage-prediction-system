import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Read dataset
df = pd.read_csv(BASE_DIR / "datasets" / "disaster_events_2021_2025.csv")

# Keep only useful columns
df = df[
    [
        "Disaster Type",
        "Location",
        "Start Year",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)",
    ]
]

# Rename columns
df.columns = [
    "Disaster_Type",
    "Location",
    "Year",
    "Total_Deaths",
    "Total_Affected",
    "Total_Damage_USD",
]

# Replace missing values
df["Total_Deaths"] = df["Total_Deaths"].fillna(0)
df["Total_Affected"] = df["Total_Affected"].fillna(0)
df["Total_Damage_USD"] = df["Total_Damage_USD"].fillna(0)

# Save cleaned dataset
output_path = BASE_DIR / "datasets" / "disaster_events_cleaned.csv"
df.to_csv(output_path, index=False)

print(df.head())

print("\nSaved:", output_path)