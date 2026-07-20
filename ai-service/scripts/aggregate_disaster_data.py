import pandas as pd

df = pd.read_csv("datasets/disaster_statewise.csv")

summary = (
    df.groupby(["State", "Year"])
      .agg(
          Disaster_Count=("Disaster_Type", "count"),
          Total_Deaths=("Total_Deaths", "sum"),
          Total_Affected=("Total_Affected", "sum"),
          Total_Damage_USD=("Total_Damage_USD", "sum")
      )
      .reset_index()
)

print(summary.head())

summary.to_csv(
    "datasets/disaster_statewise_summary.csv",
    index=False
)

print("\nSaved disaster_statewise_summary.csv")