import pandas as pd
import os

# -------------------------------------------------
# Project Paths
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

features_file = os.path.join(
    BASE_DIR,
    "datasets",
    "final_training_features.csv"
)

lpg_file = os.path.join(
    BASE_DIR,
    "datasets",
    "lpg_consumption_cleaned.csv"
)

output_file = os.path.join(
    BASE_DIR,
    "datasets",
    "final_training_features.csv"
)

# -------------------------------------------------
# Read Datasets
# -------------------------------------------------
features = pd.read_csv(features_file)
lpg = pd.read_csv(lpg_file)

print("Final Features Shape:", features.shape)
print("LPG Dataset Shape:", lpg.shape)

# -------------------------------------------------
# Merge LPG Consumption
# -------------------------------------------------
merged = features.merge(
    lpg,
    on=["State", "Year"],
    how="left"
)

print("\nAfter Merge:", merged.shape)

# -------------------------------------------------
# Remove Union Territories
# -------------------------------------------------
union_territories = [
    "Delhi",
    "Puducherry"
]

merged = merged[
    ~merged["State"].isin(union_territories)
].reset_index(drop=True)

# -------------------------------------------------
# Check Missing LPG Values
# -------------------------------------------------
missing = merged["LPG_Consumption"].isnull().sum()

print("\nRows:", len(merged))
print("\nMissing LPG Values:", missing)

if missing > 0:
    print("\nRows with Missing LPG:")
    print(
        merged.loc[
            merged["LPG_Consumption"].isnull(),
            ["State", "Year"]
        ].drop_duplicates()
    )

# -------------------------------------------------
# Save Updated Dataset
# -------------------------------------------------
merged.to_csv(output_file, index=False)

print("\nSaved:", output_file)