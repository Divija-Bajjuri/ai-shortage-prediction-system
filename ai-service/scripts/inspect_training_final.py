import pandas as pd

df = pd.read_csv("datasets/training_final.csv")
print("--- Features in training_final.csv ---")
print(list(df.columns))
print(f"\nShape: {df.shape}")
print("\nSample Rows:")
print(df.head(3))