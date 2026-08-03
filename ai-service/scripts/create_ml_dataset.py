import pandas as pd


print("=" * 60)
print("LOADING DATASETS")
print("=" * 60)

crop = pd.read_csv("datasets/final_training_features.csv")
disaster = pd.read_csv("datasets/disaster_statewise.csv")
population = pd.read_csv("datasets/population_2021_2025.csv")
lpg = pd.read_csv("datasets/lpg_consumption_cleaned.csv")
news = pd.read_csv("datasets/analyzed_news.csv")

print("Crop:", len(crop))
print("Disaster:", len(disaster))
print("Population:", len(population))
print("LPG:", len(lpg))
print("News:", len(news))


# -------------------------
# Clean state names
# -------------------------

for df in [crop, disaster, population, lpg]:
    df["State"] = (
        df["State"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

news["state"] = (
    news["state"]
    .astype(str)
    .str.strip()
    .str.lower()
)


# -------------------------
# Merge Population
# -------------------------

print("\nMerging Population...")

crop = crop.merge(
    population,
    on=["State", "Year"],
    how="left"
)


# -------------------------
# Merge LPG
# -------------------------

print("Merging LPG...")

crop = crop.merge(
    lpg,
    on=["State", "Year"],
    how="left"
)


# -------------------------
# Merge Disaster
# -------------------------

print("Merging Disaster...")

disaster_summary = (
    disaster
    .groupby(["State", "Year"], as_index=False)
    .agg({
        "Total_Deaths": "sum",
        "Total_Affected": "sum",
        "Total_Damage_USD": "sum"
    })
)

crop = crop.merge(
    disaster_summary,
    on=["State", "Year"],
    how="left"
)


# -------------------------
# Merge News
# -------------------------

print("Merging News...")

news_summary = (
    news
    .groupby("state", as_index=False)
    .agg({
        "risk_score": "mean",
        "confidence": "mean"
    })
)

news_summary.rename(
    columns={
        "state": "State",
        "risk_score": "News_Risk",
        "confidence": "News_Confidence"
    },
    inplace=True
)

crop = crop.merge(
    news_summary,
    on="State",
    how="left"
)


# -------------------------
# Fill Missing Values
# -------------------------

crop.fillna(0, inplace=True)


print("\nFinal Shape:")
print(crop.shape)

print("\nColumns:")
print(crop.columns.tolist())


crop.to_csv(
    "datasets/final_ml_dataset.csv",
    index=False
)

print("\nSUCCESS!")
print("Saved as datasets/final_ml_dataset.csv")