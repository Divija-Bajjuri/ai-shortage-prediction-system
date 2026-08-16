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

OUTPUT_FILE = DATASET_DIR / "early_warning_training.csv"

TARGET_CROPS = ["Rice", "Maize", "Wheat"]


# ============================================================
# HELPER
# ============================================================

def clean_numeric(series):
    return pd.to_numeric(series, errors="coerce")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("BUILDING EARLY WARNING TRAINING DATASET")
    print("=" * 60)

    # ========================================================
    # 1. LOAD CROP PRODUCTION
    # ========================================================

    print("\n1. Loading crop production...")

    crop = pd.read_csv(CROP_FILE)

    crop = crop[
        crop["Crop"].isin(TARGET_CROPS)
    ].copy()

    print("Crop rows:", len(crop))

    area_columns = {
        "Area-2021-22": 2021,
        "Area-2022-23": 2022,
        "Area-2023-24": 2023,
        "Area-2024-25": 2024,
        "Area-2025-26": 2025
    }

    production_columns = {
        "Production-2021-22": 2021,
        "Production-2022-23": 2022,
        "Production-2023-24": 2023,
        "Production-2024-25": 2024,
        "Production-2025-26": 2025
    }

    crop_rows = []

    for _, row in crop.iterrows():

        for area_column, year in area_columns.items():

            production_column = next(
                column
                for column, production_year
                in production_columns.items()
                if production_year == year
            )

            area = clean_numeric(
                pd.Series([row[area_column]])
            ).iloc[0]

            production = clean_numeric(
                pd.Series([row[production_column]])
            ).iloc[0]

            crop_rows.append({
                "State": row["State"],
                "Crop": row["Crop"],
                "Season": row["Season"],
                "Year": year,
                "Crop_Area": area,
                "Crop_Production": production
            })

    crop_long = pd.DataFrame(crop_rows)

    print(
        "Crop years:",
        sorted(crop_long["Year"].unique())
    )

    # Remove total rows

    crop_long = crop_long[
        crop_long["Season"]
        .astype(str)
        .str.lower()
        != "total"
    ].copy()

    # Aggregate seasons

    crop_long = (
        crop_long
        .groupby(
            ["State", "Crop", "Year"],
            as_index=False
        )
        .agg({
            "Crop_Area": "sum",
            "Crop_Production": "sum"
        })
    )

    # Yield

    crop_long["Crop_Yield"] = np.where(
        crop_long["Crop_Area"] > 0,
        crop_long["Crop_Production"]
        / crop_long["Crop_Area"],
        np.nan
    )


    # ========================================================
    # 2. LOAD AGMARKNET
    # ========================================================

    print("\n2. Loading AGMARKNET...")

    market = pd.read_csv(MARKET_FILE)

    market = market[
        market["Commodity"].isin(TARGET_CROPS)
    ].copy()

    market["Year"] = clean_numeric(
        market["Year"]
    )

    market["Arrival_Quantity"] = clean_numeric(
        market[
            "Arrival Quantity 01-01-2021 to 16-07-2026"
        ]
    )

    market["Modal_Price"] = clean_numeric(
        market[
            "Modal Price 01-01-2021 to 16-07-2026"
        ]
    )

    market = market.rename(
        columns={
            "Commodity": "Crop"
        }
    )

    market = market.dropna(
        subset=[
            "State",
            "Crop",
            "Year",
            "Arrival_Quantity",
            "Modal_Price"
        ]
    )

    market = (
        market
        .groupby(
            ["State", "Crop", "Year"],
            as_index=False
        )
        .agg({
            "Arrival_Quantity": "sum",
            "Modal_Price": "mean"
        })
    )

    market = market.rename(
        columns={
            "Arrival_Quantity":
                "Total_Arrival_Quantity",
            "Modal_Price":
                "Average_Modal_Price"
        }
    )

    print("Market rows:", len(market))

    print(
        "Market years:",
        sorted(market["Year"].unique())
    )


    # ========================================================
    # 3. LOAD POPULATION
    # ========================================================

    print("\n3. Loading population...")

    population = pd.read_csv(
        POPULATION_FILE
    )

    population["Year"] = clean_numeric(
        population["Year"]
    )

    population["Population"] = clean_numeric(
        population["Population"]
    )

    population = population[
        [
            "State",
            "Year",
            "Population"
        ]
    ].copy()

    print(
        "Population rows:",
        len(population)
    )


    # ========================================================
    # 4. LOAD DISASTERS
    # ========================================================

    print("\n4. Loading disasters...")

    disaster = pd.read_csv(
        DISASTER_FILE
    )

    disaster["Year"] = clean_numeric(
        disaster["Year"]
    )

    disaster = disaster[
        [
            "State",
            "Year",
            "Disaster_Count",
            "Total_Deaths",
            "Total_Affected",
            "Total_Damage_USD"
        ]
    ].copy()

    print(
        "Disaster rows:",
        len(disaster)
    )


    # ========================================================
    # 5. MERGE CROP + MARKET
    # ========================================================

    print("\n5. Merging crop + market...")

    df = crop_long.merge(
        market,
        on=[
            "State",
            "Crop",
            "Year"
        ],
        how="left"
    )

    print(
        "Rows after crop + market:",
        len(df)
    )


    # ========================================================
    # 6. MERGE POPULATION
    # ========================================================

    print("\n6. Merging population...")

    df = df.merge(
        population,
        on=[
            "State",
            "Year"
        ],
        how="left"
    )


    # ========================================================
    # 7. MERGE DISASTERS
    # ========================================================

    print("\n7. Merging disasters...")

    df = df.merge(
        disaster,
        on=[
            "State",
            "Year"
        ],
        how="left"
    )

    disaster_columns = [
        "Disaster_Count",
        "Total_Deaths",
        "Total_Affected",
        "Total_Damage_USD"
    ]

    for column in disaster_columns:

        df[column] = (
            df[column]
            .fillna(0)
        )


    # ========================================================
    # 8. CREATE GROWTH FEATURES
    # ========================================================

    print("\n8. Creating growth features...")

    df = df.sort_values(
        [
            "State",
            "Crop",
            "Year"
        ]
    ).reset_index(drop=True)

    df["Production_Growth"] = (
        df
        .groupby(
            ["State", "Crop"]
        )["Crop_Production"]
        .pct_change(
            fill_method=None
        )
    )

    df["Price_Growth"] = (
        df
        .groupby(
            ["State", "Crop"]
        )["Average_Modal_Price"]
        .pct_change(
            fill_method=None
        )
    )

    df["Arrival_Growth"] = (
        df
        .groupby(
            ["State", "Crop"]
        )["Total_Arrival_Quantity"]
        .pct_change(
            fill_method=None
        )
    )


    # ========================================================
    # 9. CREATE NEXT-YEAR MARKET DATA
    # ========================================================

    print("\n9. Creating next-year target...")

    future_market = market[
        [
            "State",
            "Crop",
            "Year",
            "Total_Arrival_Quantity",
            "Average_Modal_Price"
        ]
    ].copy()

    # 2022 becomes target for 2021
    # 2023 becomes target for 2022
    # etc.

    future_market["Year"] = (
        future_market["Year"] - 1
    )

    future_market = future_market.rename(
        columns={
            "Total_Arrival_Quantity":
                "Future_Arrival",
            "Average_Modal_Price":
                "Future_Price"
        }
    )

    df = df.merge(
        future_market,
        on=[
            "State",
            "Crop",
            "Year"
        ],
        how="left"
    )


    # ========================================================
    # 10. REMOVE 2025 FEATURE YEAR
    # ========================================================

    # --------------------------------------------------------
    # 2025 -> 2026 prediction is NOT available because
    # our crop-production dataset only goes through 2025.
    #
    # Therefore 2025 must NEVER become a training row.
    # --------------------------------------------------------

    rows_before_2025_removal = len(df)

    df = df[
        df["Year"] < 2025
    ].copy()

    removed_2025 = (
        rows_before_2025_removal
        - len(df)
    )

    print(
        "Removed 2025 rows without 2026 target:",
        removed_2025
    )


    # ========================================================
    # 11. CREATE HISTORICAL THRESHOLDS
    # ========================================================

    print("\n10. Creating historical thresholds...")

    df["Low_Supply_Threshold"] = np.nan

    df["High_Price_Threshold"] = np.nan

    for crop_name in TARGET_CROPS:

        crop_mask = (
            df["Crop"] == crop_name
        )

        years = sorted(
            df.loc[
                crop_mask,
                "Year"
            ]
            .dropna()
            .unique()
        )

        for year in years:

            historical_mask = (
                crop_mask
                & (df["Year"] <= year)
            )

            historical_arrivals = (
                df.loc[
                    historical_mask,
                    "Total_Arrival_Quantity"
                ]
                .dropna()
            )

            historical_prices = (
                df.loc[
                    historical_mask,
                    "Average_Modal_Price"
                ]
                .dropna()
            )

            if len(historical_arrivals) > 0:

                low_supply = (
                    historical_arrivals
                    .quantile(0.30)
                )

                df.loc[
                    crop_mask
                    & (df["Year"] == year),
                    "Low_Supply_Threshold"
                ] = low_supply

            if len(historical_prices) > 0:

                high_price = (
                    historical_prices
                    .quantile(0.70)
                )

                df.loc[
                    crop_mask
                    & (df["Year"] == year),
                    "High_Price_Threshold"
                ] = high_price


    # ========================================================
    # 12. CREATE SHORTAGE TARGET
    # ========================================================

    print("\n11. Creating shortage target...")

    # --------------------------------------------------------
    # Shortage = 1 when:
    #
    # Future arrival <= historical low-supply threshold
    #
    # AND
    #
    # Future price >= historical high-price threshold
    #
    # Otherwise shortage = 0.
    # --------------------------------------------------------

    has_future_data = (
        df["Future_Arrival"].notna()
        &
        df["Future_Price"].notna()
    )

    shortage_condition = (
        (
            df["Future_Arrival"]
            <= df["Low_Supply_Threshold"]
        )
        &
        (
            df["Future_Price"]
            >= df["High_Price_Threshold"]
        )
    )

    df["Shortage_Target"] = np.where(
        has_future_data,
        np.where(
            shortage_condition,
            1,
            0
        ),
        np.nan
    )


    # ========================================================
    # 13. REMOVE CURRENT MARKET MISSING ROWS
    # ========================================================

    before_market_removal = len(df)

    df = df.dropna(
        subset=[
            "Total_Arrival_Quantity",
            "Average_Modal_Price"
        ]
    )

    removed_market = (
        before_market_removal
        - len(df)
    )

    print(
        "Removed rows without market data:",
        removed_market
    )


    # ========================================================
    # 14. REMOVE ROWS WITHOUT NEXT-YEAR TARGET
    # ========================================================

    before_target_removal = len(df)

    df = df.dropna(
        subset=[
            "Shortage_Target"
        ]
    )

    removed_target = (
        before_target_removal
        - len(df)
    )

    print(
        "Removed rows without next-year target:",
        removed_target
    )


    # ========================================================
    # 15. REMOVE FUTURE INFORMATION
    # ========================================================

    df = df.drop(
        columns=[
            "Future_Arrival",
            "Future_Price",
            "Low_Supply_Threshold",
            "High_Price_Threshold"
        ],
        errors="ignore"
    )


    # ========================================================
    # 16. FINAL COLUMNS
    # ========================================================

    final_columns = [
        "Crop",
        "State",
        "Year",

        "Crop_Area",
        "Crop_Production",
        "Crop_Yield",

        "Total_Arrival_Quantity",
        "Average_Modal_Price",

        "Population",

        "Disaster_Count",
        "Total_Deaths",
        "Total_Affected",
        "Total_Damage_USD",

        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth",

        "Shortage_Target"
    ]

    df = df[
        final_columns
    ].copy()


    # ========================================================
    # 17. DATA TYPES
    # ========================================================

    df["Year"] = (
        df["Year"]
        .astype(int)
    )

    df["Shortage_Target"] = (
        df["Shortage_Target"]
        .astype(int)
    )


    # ========================================================
    # 18. SORT
    # ========================================================

    df = df.sort_values(
        [
            "Year",
            "Crop",
            "State"
        ]
    ).reset_index(drop=True)


    # ========================================================
    # 19. FINAL REPORT
    # ========================================================

    print("\n" + "=" * 60)
    print("FINAL DATASET")
    print("=" * 60)

    print(
        "Shape:",
        df.shape
    )

    print("\nYears:")

    print(
        df["Year"]
        .value_counts()
        .sort_index()
    )

    print("\nCrops:")

    print(
        df["Crop"]
        .value_counts()
    )

    print("\nStates:")

    print(
        df["State"]
        .nunique()
    )

    print("\nTarget:")

    print(
        df["Shortage_Target"]
        .value_counts()
        .sort_index()
    )

    print("\nTarget percentage:")

    print(
        (
            df["Shortage_Target"]
            .value_counts(
                normalize=True
            )
            .sort_index()
            * 100
        ).round(2)
    )

    print("\nMissing values:")

    print(
        df.isna()
        .sum()
        .sort_values(
            ascending=False
        )
    )

    print("\nRows by year:")

    print(
        df.groupby("Year")
        .size()
    )


    # ========================================================
    # 20. SAVE
    # ========================================================

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nSaved:")
    print(OUTPUT_FILE)

    print("\n" + "=" * 60)
    print("DATASET BUILD COMPLETE")
    print("=" * 60)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()