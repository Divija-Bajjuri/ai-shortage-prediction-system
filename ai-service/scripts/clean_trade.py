import pandas as pd
import os

INPUT_FILE = "datasets/trade_2021_2025.csv"
OUTPUT_FILE = "datasets/trade_cleaned.csv"


def clean_trade_dataset():
    print("Loading trade dataset...")

    df = pd.read_csv(INPUT_FILE)

    print(f"Original rows: {len(df)}")

    # Remove rows that are report headers
    df = df[
        ~df.iloc[:, 0].astype(str).str.contains(
            "Report Generated|S.No.", case=False, na=False
        )
    ]

    # Rename columns
    df = df.rename(columns={
        df.columns[0]: "Serial_No",
        df.columns[1]: "HS_Code",
        df.columns[2]: "Commodity",
        df.columns[3]: "Previous_Year_Value",
        df.columns[4]: "Previous_Share",
        df.columns[5]: "Current_Year_Value",
        df.columns[6]: "Current_Share",
        df.columns[7]: "Growth_Percent"
    })

    # Keep only useful columns
    keep_columns = [
        "Trade_Type",
        "Year",
        "HS_Code",
        "Commodity",
        "Previous_Year_Value",
        "Current_Year_Value",
        "Growth_Percent"
    ]

    df = df[keep_columns]

    # Remove completely empty rows
    df = df.dropna(how="all")

    # Remove rows without commodity names
    df = df[df["Commodity"].notna()]
    df = df[df["Commodity"].astype(str).str.strip() != ""]

    # Convert numeric columns
    numeric_cols = [
        "Previous_Year_Value",
        "Current_Year_Value",
        "Growth_Percent"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Save cleaned dataset
    os.makedirs("datasets", exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nTrade dataset cleaned successfully.")
    print(f"Final rows: {len(df)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    clean_trade_dataset()