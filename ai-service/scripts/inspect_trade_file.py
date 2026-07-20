from pathlib import Path
import pandas as pd

file = Path(__file__).resolve().parent.parent / "datasets" / "exports" / "export_2021_2022.csv"

df = pd.read_csv(file, skiprows=2)

print(df.head())

print("\nColumns:")
print(df.columns.tolist())