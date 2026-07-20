import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "datasets" / "disaster_events_cleaned.csv")

states = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chhattisgarh",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal"
]

rows = []

for _, row in df.iterrows():
    location = str(row["Location"])

    for state in states:
        if state.lower() in location.lower():
            rows.append({
                "State": state,
                "Year": row["Year"],
                "Disaster_Type": row["Disaster_Type"],
                "Total_Deaths": row["Total_Deaths"],
                "Total_Affected": row["Total_Affected"],
                "Total_Damage_USD": row["Total_Damage_USD"]
            })

new_df = pd.DataFrame(rows)

print(new_df.head())

print("\nRows:", len(new_df))

new_df.to_csv(
    BASE_DIR / "datasets" / "disaster_statewise.csv",
    index=False
)

print("\nSaved disaster_statewise.csv")