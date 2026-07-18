import pandas as pd

df = pd.read_csv("datasets/agmarknet_price_arrival_2021_2026.csv")

df.columns = df.iloc[0]
df = df[1:]
df = df.reset_index(drop=True)

print(df.head())

print("\nColumns:")
print(df.columns.tolist())

df.to_csv("datasets/agmarknet_cleaned.csv", index=False)

print("\nSaved as agmarknet_cleaned.csv")