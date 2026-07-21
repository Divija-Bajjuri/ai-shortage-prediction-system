import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

training_file = os.path.join(
    BASE_DIR,
    "datasets",
    "training_final.csv"
)

lpg_file = os.path.join(
    BASE_DIR,
    "datasets",
    "lpg_consumption_cleaned.csv"
)

output_file = os.path.join(
    BASE_DIR,
    "datasets",
    "training_with_lpg.csv"
)

# Read datasets
training = pd.read_csv(training_file)
lpg = pd.read_csv(lpg_file)

# Merge
merged = training.merge(
    lpg,
    on=["State", "Year"],
    how="left"
)

# Print summary
print(merged.head())

print("\nRows:", len(merged))

print("\nMissing LPG Values:")
print(merged["LPG_Consumption"].isnull().sum())

if merged["LPG_Consumption"].isnull().sum() > 0:
    print("\nRows with Missing LPG:")
    print(
        merged[merged["LPG_Consumption"].isnull()][["State", "Year"]]
        .drop_duplicates()
    )

# Save
merged.to_csv(output_file, index=False)

print("\nSaved:", output_file)