import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "datasets"

# Existing training features
features = pd.read_csv(DATASET_DIR / "final_training_features.csv")

# Disaster summary
disaster = pd.read_csv(DATASET_DIR / "disaster_statewise_summary.csv")

# Merge
merged = features.merge(
    disaster,
    on=["State", "Year"],
    how="left"
)

# Fill states/years with no disasters
cols = [
    "Disaster_Count",
    "Total_Deaths",
    "Total_Affected",
    "Total_Damage_USD"
]

merged[cols] = merged[cols].fillna(0)

print(merged.head())

print("\nRows:", len(merged))

merged.to_csv(
    DATASET_DIR / "training_with_disasters.csv",
    index=False
)

print("\nSaved training_with_disasters.csv")