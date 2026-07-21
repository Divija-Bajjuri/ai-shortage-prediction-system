import pandas as pd
import os

# -------------------------------------------------
# File Paths
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

input_file = os.path.join(
    BASE_DIR,
    "datasets",
    "lpg_consumption_2021_2025.csv"
)

output_file = os.path.join(
    BASE_DIR,
    "datasets",
    "lpg_consumption_cleaned.csv"
)

# -------------------------------------------------
# Read Dataset
# -------------------------------------------------
df = pd.read_csv(input_file)

# -------------------------------------------------
# Remove Serial Number Column
# -------------------------------------------------
if "Sl. No." in df.columns:
    df = df.drop(columns=["Sl. No."])

# -------------------------------------------------
# Rename State Column
# -------------------------------------------------
df = df.rename(columns={
    "State/UT-wise": "State"
})

# -------------------------------------------------
# Convert Wide Format to Long Format
# -------------------------------------------------
df = df.melt(
    id_vars=["State"],
    var_name="Year",
    value_name="LPG_Consumption"
)

# -------------------------------------------------
# Convert Years
# -------------------------------------------------
year_mapping = {
    "2020-21": 2020,
    "2021-22": 2021,
    "2022-23": 2022,
    "2023-24": 2023,
    "2024-25": 2024
}

df["Year"] = df["Year"].map(year_mapping)

# -------------------------------------------------
# Fix State Names
# -------------------------------------------------
df["State"] = df["State"].replace({
    "Chhatisgarh": "Chhattisgarh",
    "Pondicherry": "Puducherry",
    "Andaman and Nicobar Isalnds": "Andaman and Nicobar Islands",
    "Dadra and Nagar Haveli D": "Dadra and Nagar Haveli and Daman and Diu"
})

# -------------------------------------------------
# Keep Only 2021–2024
# -------------------------------------------------
df = df[df["Year"] >= 2021]

# -------------------------------------------------
# Remove Union Territories
# -------------------------------------------------
union_territories = [
    "Andaman and Nicobar Islands",
    "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi",
    "Jammu and Kashmir",
    "Ladakh",
    "Lakshadweep",
    "Puducherry"
]

df = df[~df["State"].isin(union_territories)]

# -------------------------------------------------
# Convert LPG Consumption to Numeric
# -------------------------------------------------
df["LPG_Consumption"] = (
    df["LPG_Consumption"]
    .astype(str)
    .str.replace(",", "", regex=False)
)

df["LPG_Consumption"] = pd.to_numeric(
    df["LPG_Consumption"],
    errors="coerce"
)

# -------------------------------------------------
# Reset Index
# -------------------------------------------------
df = df.reset_index(drop=True)

# -------------------------------------------------
# Save Cleaned Dataset
# -------------------------------------------------
df.to_csv(output_file, index=False)

# -------------------------------------------------
# Print Summary
# -------------------------------------------------
print(df.head())

print("\nRows:", len(df))

print("\nStates:", df["State"].nunique())

print("\nYears:")
print(sorted(df["Year"].unique()))

print("\nMissing Values:")
print(df.isnull().sum())

print("\nState Names:")
print(sorted(df["State"].unique()))

print("\nSaved:", output_file)