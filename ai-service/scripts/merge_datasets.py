import os
import pandas as pd


# -----------------------------
# File locations
# -----------------------------
PRODUCTION_FILE = "datasets/crop_production.csv"
RAINFALL_FILE = "datasets/rainfall.csv"
MARKET_FILE = "datasets/agmarknet_prices.csv"
NEWS_FILE = "datasets/analyzed_news.csv"

OUTPUT_FILE = "datasets/final_training_dataset.csv"


def load_csv(path):
    if not os.path.exists(path):
        print(f"Missing file: {path}")
        return None

    df = pd.read_csv(path)
    print(f"Loaded {path} ({len(df)} rows)")
    return df


def main():

    production = load_csv(PRODUCTION_FILE)
    rainfall = load_csv(RAINFALL_FILE)
    market = load_csv(MARKET_FILE)
    news = load_csv(NEWS_FILE)

    print("\n------------ DATASET SUMMARY ------------")

    datasets = {
        "Production": production,
        "Rainfall": rainfall,
        "Market": market,
        "News": news
    }

    for name, df in datasets.items():
        if df is None:
            continue

        print(f"\n{name}")

        print("Columns:")
        print(list(df.columns))

        print("\nFirst 5 rows:")
        print(df.head())

    print("\nInspection complete.")


if __name__ == "__main__":
    main()
    