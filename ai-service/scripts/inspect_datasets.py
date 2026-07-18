import pandas as pd

datasets = {
    "Agmarknet": "datasets/agmarknet_price_arrival_2021_2026.csv",
    "Rainfall": "datasets/rainfall_2021_2025.csv",
    "Crop Production": "datasets/crop_production_2021_2025.csv"
}

for name, path in datasets.items():
    print("\n" + "=" * 50)
    print(f"Dataset: {name}")

    df = pd.read_csv(path)

    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nFirst 5 Rows:")
    print(df.head())