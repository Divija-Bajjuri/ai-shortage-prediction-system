import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

DATASET_PATH = Path("datasets/early_warning_training.csv")

TARGET = "Shortage_Target"

FEATURE_COLUMNS = [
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
]


# ============================================================
# LOAD DATASET
# ============================================================

def load_dataset():
    print("=" * 70)
    print("EARLY WARNING FEATURE ANALYSIS")
    print("=" * 70)

    print("\nLoading dataset...")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    # Replace infinite values with NaN
    df = df.replace([np.inf, -np.inf], np.nan)

    print(f"Dataset shape: {df.shape}")

    return df


# ============================================================
# BASIC INFORMATION
# ============================================================

def basic_information(df):
    print("\n" + "=" * 70)
    print("1. BASIC DATASET INFORMATION")
    print("=" * 70)

    print("\nColumns:")
    for column in df.columns:
        print(f"- {column}")

    print("\nData types:")
    print(df.dtypes)

    print("\nYears:")
    print(sorted(df["Year"].dropna().unique()))

    print("\nCrops:")
    print(df["Crop"].value_counts())

    print("\nNumber of states:")
    print(df["State"].nunique())

    print("\nTarget distribution:")
    print(df[TARGET].value_counts())

    print("\nTarget percentage:")
    print(
        (df[TARGET].value_counts(normalize=True) * 100)
        .round(2)
    )


# ============================================================
# MISSING VALUE ANALYSIS
# ============================================================

def missing_value_analysis(df):
    print("\n" + "=" * 70)
    print("2. MISSING VALUE ANALYSIS")
    print("=" * 70)

    analysis = []

    for column in FEATURE_COLUMNS:
        missing_count = df[column].isna().sum()
        total_count = len(df)
        missing_percentage = (
            missing_count / total_count * 100
        )

        analysis.append(
            {
                "Feature": column,
                "Missing_Count": missing_count,
                "Missing_Percentage": round(
                    missing_percentage, 2
                ),
            }
        )

    result = pd.DataFrame(analysis)

    print("\nMissing values:")
    print(result.to_string(index=False))

    print("\nFeatures with more than 25% missing:")
    high_missing = result[
        result["Missing_Percentage"] > 25
    ]

    if high_missing.empty:
        print("None")
    else:
        print(high_missing.to_string(index=False))


# ============================================================
# MISSING VALUES BY YEAR
# ============================================================

def missing_values_by_year(df):
    print("\n" + "=" * 70)
    print("3. MISSING VALUES BY YEAR")
    print("=" * 70)

    important_features = [
        "Crop_Area",
        "Crop_Production",
        "Crop_Yield",
        "Total_Arrival_Quantity",
        "Average_Modal_Price",
        "Population",
        "Disaster_Count",
        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth",
    ]

    for year in sorted(df["Year"].unique()):

        year_df = df[df["Year"] == year]

        print(f"\nYear: {year}")
        print("-" * 50)

        for feature in important_features:

            if feature not in df.columns:
                continue

            missing = year_df[feature].isna().sum()

            print(
                f"{feature:<28} "
                f"{missing:>3} missing / "
                f"{len(year_df):>3}"
            )


# ============================================================
# UNIQUE VALUES / CONSTANT FEATURES
# ============================================================

def uniqueness_analysis(df):
    print("\n" + "=" * 70)
    print("4. FEATURE VARIATION ANALYSIS")
    print("=" * 70)

    result = []

    for column in FEATURE_COLUMNS:

        unique_values = df[column].nunique(
            dropna=True
        )

        result.append(
            {
                "Feature": column,
                "Unique_Values": unique_values,
            }
        )

    result_df = pd.DataFrame(result)

    print("\nUnique values:")
    print(result_df.to_string(index=False))

    print("\nConstant features:")

    constant_features = result_df[
        result_df["Unique_Values"] <= 1
    ]

    if constant_features.empty:
        print("None")
    else:
        print(
            constant_features.to_string(
                index=False
            )
        )


# ============================================================
# NUMERIC STATISTICS
# ============================================================

def numeric_statistics(df):
    print("\n" + "=" * 70)
    print("5. NUMERIC FEATURE STATISTICS")
    print("=" * 70)

    numeric_features = [
        column
        for column in FEATURE_COLUMNS
        if column not in ["Crop", "State"]
    ]

    statistics = df[numeric_features].describe().T

    statistics = statistics[
        [
            "count",
            "mean",
            "std",
            "min",
            "25%",
            "50%",
            "75%",
            "max",
        ]
    ]

    print(
        statistics.round(3).to_string()
    )


# ============================================================
# TARGET RELATIONSHIP
# ============================================================

def target_relationship_analysis(df):
    print("\n" + "=" * 70)
    print("6. FEATURE RELATIONSHIP WITH TARGET")
    print("=" * 70)

    numeric_features = [
        column
        for column in FEATURE_COLUMNS
        if column not in ["Crop", "State"]
        and column != TARGET
    ]

    correlations = []

    for feature in numeric_features:

        valid = df[[feature, TARGET]].dropna()

        if len(valid) < 2:
            correlation = np.nan
        else:
            correlation = valid[feature].corr(
                valid[TARGET]
            )

        correlations.append(
            {
                "Feature": feature,
                "Correlation_With_Target": correlation,
            }
        )

    result = pd.DataFrame(correlations)

    result["Absolute_Correlation"] = (
        result["Correlation_With_Target"]
        .abs()
    )

    result = result.sort_values(
        "Absolute_Correlation",
        ascending=False,
    )

    print(
        result[
            [
                "Feature",
                "Correlation_With_Target",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )


# ============================================================
# TARGET RATE BY CROP
# ============================================================

def target_by_crop(df):
    print("\n" + "=" * 70)
    print("7. TARGET RATE BY CROP")
    print("=" * 70)

    result = (
        df.groupby("Crop")[TARGET]
        .agg(
            Count="count",
            Shortages="sum",
            Shortage_Rate="mean",
        )
        .reset_index()
    )

    result["Shortage_Rate"] *= 100

    print(
        result.round(2).to_string(index=False)
    )


# ============================================================
# TARGET RATE BY STATE
# ============================================================

def target_by_state(df):
    print("\n" + "=" * 70)
    print("8. TARGET RATE BY STATE")
    print("=" * 70)

    result = (
        df.groupby("State")[TARGET]
        .agg(
            Count="count",
            Shortages="sum",
            Shortage_Rate="mean",
        )
        .reset_index()
    )

    result["Shortage_Rate"] *= 100

    result = result.sort_values(
        "Shortage_Rate",
        ascending=False,
    )

    print(
        result.round(2).to_string(index=False)
    )


# ============================================================
# TARGET RATE BY YEAR
# ============================================================

def target_by_year(df):
    print("\n" + "=" * 70)
    print("9. TARGET RATE BY YEAR")
    print("=" * 70)

    result = (
        df.groupby("Year")[TARGET]
        .agg(
            Count="count",
            Shortages="sum",
            Shortage_Rate="mean",
        )
        .reset_index()
    )

    result["Shortage_Rate"] *= 100

    print(
        result.round(2).to_string(index=False)
    )


# ============================================================
# GROWTH FEATURE ANALYSIS
# ============================================================

def growth_feature_analysis(df):
    print("\n" + "=" * 70)
    print("10. GROWTH FEATURE ANALYSIS")
    print("=" * 70)

    growth_features = [
        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth",
    ]

    for feature in growth_features:

        print(f"\n{feature}")

        print("-" * 50)

        for year in sorted(df["Year"].unique()):

            year_df = df[df["Year"] == year]

            available = year_df[feature].notna().sum()
            missing = year_df[feature].isna().sum()

            print(
                f"{year}: "
                f"{available} available, "
                f"{missing} missing"
            )


# ============================================================
# CHECK FOR POSSIBLE LEAKAGE
# ============================================================

def leakage_analysis(df):
    print("\n" + "=" * 70)
    print("11. POSSIBLE TARGET LEAKAGE ANALYSIS")
    print("=" * 70)

    print(
        """
Important rule:

The model is supposed to predict future-year shortage risk.

For example:

2021 features -> predict 2022 shortage
2022 features -> predict 2023 shortage
2023 features -> predict 2024 shortage
2024 features -> predict 2025 shortage

Therefore, features must represent information available
before the target year.
"""
    )

    suspicious_features = [
        "Total_Arrival_Quantity",
        "Average_Modal_Price",
        "Crop_Area",
        "Crop_Production",
        "Crop_Yield",
        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth",
    ]

    print("Features requiring temporal verification:")

    for feature in suspicious_features:
        print(f"- {feature}")

    print(
        "\nIMPORTANT:"
        "\nThe current dataset structure should be checked to ensure "
        "these values correspond to the prediction/input year "
        "rather than the target year."
    )


# ============================================================
# CHECK STATE DOMINANCE
# ============================================================

def state_distribution_analysis(df):
    print("\n" + "=" * 70)
    print("12. STATE DISTRIBUTION")
    print("=" * 70)

    result = (
        df.groupby("State")
        .agg(
            Rows=("State", "size"),
            Shortages=(TARGET, "sum"),
            Shortage_Rate=(TARGET, "mean"),
        )
        .reset_index()
    )

    result["Shortage_Rate"] *= 100

    result = result.sort_values(
        "Rows",
        ascending=False,
    )

    print(
        result.round(2).to_string(index=False)
    )


# ============================================================
# CHECK CROP-STATE COVERAGE
# ============================================================

def crop_state_coverage(df):
    print("\n" + "=" * 70)
    print("13. CROP-STATE COVERAGE")
    print("=" * 70)

    coverage = (
        df.groupby("Crop")["State"]
        .nunique()
        .reset_index()
    )

    coverage.columns = [
        "Crop",
        "Number_of_States",
    ]

    print(
        coverage.to_string(index=False)
    )

    print("\nRows by crop and year:")

    result = pd.crosstab(
        df["Year"],
        df["Crop"],
    )

    print(result)


# ============================================================
# FINAL RECOMMENDATION
# ============================================================

def final_recommendation(df):
    print("\n" + "=" * 70)
    print("14. FEATURE ANALYSIS CONCLUSION")
    print("=" * 70)

    print(
        """
Based on this analysis:

1. Growth features naturally have missing values in the
   earliest year because previous-year data is unavailable.

2. Missing values should be handled by the ML pipeline,
   rather than replacing unavailable growth values with zero.

3. The first walk-forward split is expected to be weaker
   because only one historical year is available for training.

4. State and crop categorical variables should be retained
   initially, but their influence should be monitored.

5. The most important issue to verify before final tuning is
   temporal leakage: every feature used to predict a future
   year must represent information available before that
   future year.

6. The current target is a market-stress proxy, not a directly
   observed shortage label. Therefore, model performance should
   be described honestly as prediction of the defined
   market-stress target.

7. Do not tune the model until feature timing and leakage
   have been verified.
"""
    )


# ============================================================
# MAIN
# ============================================================

def main():

    df = load_dataset()

    basic_information(df)

    missing_value_analysis(df)

    missing_values_by_year(df)

    uniqueness_analysis(df)

    numeric_statistics(df)

    target_relationship_analysis(df)

    target_by_crop(df)

    target_by_state(df)

    target_by_year(df)

    growth_feature_analysis(df)

    leakage_analysis(df)

    state_distribution_analysis(df)

    crop_state_coverage(df)

    final_recommendation(df)

    print("\n" + "=" * 70)
    print("FEATURE ANALYSIS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()