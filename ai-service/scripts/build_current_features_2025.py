import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================
BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_DIR = BASE_DIR / "datasets"

CROP_FILE = DATASET_DIR / "crop_standardized.csv"
MARKET_FILE = DATASET_DIR / "agmarknet_standardized.csv"
POPULATION_FILE = DATASET_DIR / "population_2021_2025.csv"
DISASTER_FILE = DATASET_DIR / "disaster_statewise_summary.csv"
OUTPUT_FILE = DATASET_DIR / "current_features_2025.csv"

TARGET_CROPS = ["Rice", "Maize", "Wheat"]

def clean_numeric(series):
    return pd.to_numeric(series, errors="coerce")

def main():
    print("=" * 60)
    print("BUILDING CURRENT FEATURE STORE (2025) FOR 2026 PREDICTION")
    print("=" * 60)

    # 1. CROP DATA (Loading all years to ensure growth calculations work)
    print("1. Loading crop production...")
    crop = pd.read_csv(CROP_FILE)
    crop = crop[crop["Crop"].isin(TARGET_CROPS)].copy()

    area_columns = {"Area-2021-22": 2021, "Area-2022-23": 2022, "Area-2023-24": 2023, "Area-2024-25": 2024, "Area-2025-26": 2025}
    production_columns = {"Production-2021-22": 2021, "Production-2022-23": 2022, "Production-2023-24": 2023, "Production-2024-25": 2024, "Production-2025-26": 2025}
    
    crop_rows = []
    for _, row in crop.iterrows():
        for area_col, year in area_columns.items():
            prod_col = next(c for c, y in production_columns.items() if y == year)
            area = clean_numeric(pd.Series([row[area_col]])).iloc[0]
            prod = clean_numeric(pd.Series([row[prod_col]])).iloc[0]
            crop_rows.append({"State": row["State"], "Crop": row["Crop"], "Season": row["Season"], "Year": year, "Crop_Area": area, "Crop_Production": prod})

    crop_long = pd.DataFrame(crop_rows)
    crop_long = crop_long[crop_long["Season"].astype(str).str.lower() != "total"].copy()
    crop_long = crop_long.groupby(["State", "Crop", "Year"], as_index=False).agg({"Crop_Area": "sum", "Crop_Production": "sum"})
    crop_long["Crop_Yield"] = np.where(crop_long["Crop_Area"] > 0, crop_long["Crop_Production"] / crop_long["Crop_Area"], np.nan)

    # 2. MARKET DATA
    print("2. Loading AGMARKNET...")
    market = pd.read_csv(MARKET_FILE)
    market = market[market["Commodity"].isin(TARGET_CROPS)].copy()
    market["Year"] = clean_numeric(market["Year"])
    market["Arrival_Quantity"] = clean_numeric(market["Arrival Quantity 01-01-2021 to 16-07-2026"])
    market["Modal_Price"] = clean_numeric(market["Modal Price 01-01-2021 to 16-07-2026"])
    market = market.rename(columns={"Commodity": "Crop"}).dropna(subset=["State", "Crop", "Year", "Arrival_Quantity", "Modal_Price"])
    market = market.groupby(["State", "Crop", "Year"], as_index=False).agg({"Arrival_Quantity": "sum", "Modal_Price": "mean"})
    market = market.rename(columns={"Arrival_Quantity": "Total_Arrival_Quantity", "Modal_Price": "Average_Modal_Price"})

    # 3 & 4. POPULATION & DISASTERS
    print("3. Loading population and disasters...")
    population = pd.read_csv(POPULATION_FILE)
    population["Year"] = clean_numeric(population["Year"])
    population["Population"] = clean_numeric(population["Population"])
    population = population[["State", "Year", "Population"]].copy()

    disaster = pd.read_csv(DISASTER_FILE)
    disaster["Year"] = clean_numeric(disaster["Year"])
    disaster = disaster[["State", "Year", "Disaster_Count", "Total_Deaths", "Total_Affected", "Total_Damage_USD"]].copy()

    # 5. MERGE
    print("4. Merging all features...")
    df = crop_long.merge(market, on=["State", "Crop", "Year"], how="left")
    df = df.merge(population, on=["State", "Year"], how="left")
    df = df.merge(disaster, on=["State", "Year"], how="left")
    
    for col in ["Disaster_Count", "Total_Deaths", "Total_Affected", "Total_Damage_USD"]:
        df[col] = df[col].fillna(0)

    # 6. GROWTH CALCULATIONS (Requires prior years)
    print("5. Calculating temporal growth features...")
    df = df.sort_values(["State", "Crop", "Year"]).reset_index(drop=True)
    df["Production_Growth"] = df.groupby(["State", "Crop"])["Crop_Production"].pct_change(fill_method=None)
    df["Price_Growth"] = df.groupby(["State", "Crop"])["Average_Modal_Price"].pct_change(fill_method=None)
    df["Arrival_Growth"] = df.groupby(["State", "Crop"])["Total_Arrival_Quantity"].pct_change(fill_method=None)

    # Apply our previous inf fix to ensure valid data
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    # 7. ISOLATE 2025 DATA FOR FORECASTING
    print("6. Isolating 2025 feature store...")
    df_2025 = df[df["Year"] == 2025].copy()

    # Final feature selection (Match exactly what XGBoost expects)
    final_cols = [
        "Crop", "State", "Year", "Crop_Area", "Crop_Production", "Crop_Yield", 
        "Total_Arrival_Quantity", "Average_Modal_Price", "Population", 
        "Disaster_Count", "Total_Deaths", "Total_Affected", "Total_Damage_USD", 
        "Production_Growth", "Price_Growth", "Arrival_Growth"
    ]
    df_2025 = df_2025[final_cols].copy()
    
    # Drop rows missing critical model inputs
    df_2025 = df_2025.dropna(subset=["Total_Arrival_Quantity", "Average_Modal_Price", "Crop_Production"])

    print("\n" + "=" * 60)
    print("FINAL 2025 FEATURE STORE SUMMARY")
    print("=" * 60)
    print(f"Total Prediction Rows Ready for 2026: {len(df_2025)}")
    print("\nMissing Values:")
    print(df_2025.isna().sum().sort_values(ascending=False))
    
    df_2025.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved successfully to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()