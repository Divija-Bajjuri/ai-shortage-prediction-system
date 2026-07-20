from pathlib import Path
import pandas as pd

DATA_FOLDER = Path(__file__).resolve().parent.parent / "datasets" / "exports"

all_data = []

for file in DATA_FOLDER.glob("*.csv"):

    print("Reading:", file.name)

    df = pd.read_csv(file)

    # Add Trade Type
    if "export" in file.name.lower():
        trade_type = "Export"
    else:
        trade_type = "Import"

    # Extract Year
    year = file.stem.split("_")[1] + "-" + file.stem.split("_")[2]

    df["Trade_Type"] = trade_type
    df["Year"] = year

    all_data.append(df)

combined = pd.concat(all_data, ignore_index=True)

print("\nRows:", len(combined))
print("Columns:", combined.columns.tolist())

output = DATA_FOLDER.parent / "trade_2021_2025.csv"

combined.to_csv(output, index=False)

print("\nSaved:", output)