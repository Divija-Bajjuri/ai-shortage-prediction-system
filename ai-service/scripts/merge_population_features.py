import pandas as pd
import os

base_path = os.path.join(os.path.dirname(__file__), "..", "datasets")

training = pd.read_csv(
    os.path.join(base_path, "training_with_disasters.csv")
)

population = pd.read_csv(
    os.path.join(base_path, "population_2021_2025.csv")
)

merged = training.merge(
    population,
    on=["State", "Year"],
    how="left"
)

print(merged.head())

print("\nRows:", len(merged))

print("\nMissing Population:")
print(merged["Population"].isnull().sum())
print("\nStates with missing population:")
print(
    merged[merged["Population"].isnull()][["State", "Year"]]
    .drop_duplicates()
)

merged.to_csv(
    os.path.join(base_path, "training_with_population.csv"),
    index=False
)

print("\nSaved training_with_population.csv")