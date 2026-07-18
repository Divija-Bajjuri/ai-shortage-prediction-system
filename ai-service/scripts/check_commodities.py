import pandas as pd

df = pd.read_csv("datasets/agmarknet_cleaned.csv")

commodities = df["Commodity"].dropna().unique()

print("Total Commodities:")
print(len(commodities))

print("\nUnique Commodities:")
for commodity in sorted(commodities):
    print(commodity)