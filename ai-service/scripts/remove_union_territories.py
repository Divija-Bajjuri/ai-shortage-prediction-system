import pandas as pd
import os

base_path = os.path.join(os.path.dirname(__file__), "..", "datasets")

df = pd.read_csv(os.path.join(base_path, "training_with_population.csv"))

df = df[~df["State"].isin(["Delhi", "Puducherry"])]

print("Rows:", len(df))
print("\nStates:")
print(sorted(df["State"].unique()))

df.to_csv(
    os.path.join(base_path, "training_final.csv"),
    index=False
)

print("\nSaved training_final.csv")