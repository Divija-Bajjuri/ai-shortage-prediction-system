import pandas as pd

agmarknet = pd.read_csv("datasets/agmarknet_cleaned.csv")
rainfall = pd.read_csv("datasets/rainfall_2021_2025.csv")
crop = pd.read_csv("datasets/crop_production_2021_2025.csv")

a_states = set(agmarknet["State/UT"].dropna().unique())
r_states = set(rainfall["State"].dropna().unique())
c_states = set(crop["State"].dropna().unique())

print("--- ALL UNIQUE AGMARKNET STATES ---")
print(sorted(list(a_states)))

print("\n--- ALL UNIQUE RAINFALL STATES ---")
print(sorted(list(r_states)))

print("\n--- ALL UNIQUE CROP STATES ---")
print(sorted(list(c_states)))