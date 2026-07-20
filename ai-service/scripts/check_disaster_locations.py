import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(BASE_DIR / "datasets" / "disaster_events_cleaned.csv")

print("Unique Locations:\n")

for loc in sorted(df["Location"].dropna().unique()):
    print(loc)