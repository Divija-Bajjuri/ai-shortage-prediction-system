import pandas as pd

df = pd.read_csv("datasets/disaster_statewise_summary.csv")

print("Total States:")
print(df["State"].nunique())

print("\nStates:")
for s in sorted(df["State"].unique()):
    print(s)