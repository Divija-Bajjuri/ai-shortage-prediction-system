import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

lpg = pd.read_csv(os.path.join(BASE_DIR, "datasets", "lpg_consumption_cleaned.csv"))
training = pd.read_csv(os.path.join(BASE_DIR, "datasets", "training_final.csv"))

lpg_states = set(lpg["State"].unique())
training_states = set(training["State"].unique())

print("LPG States:", len(lpg_states))
print("Training States:", len(training_states))

print("\nMissing in LPG:")
print(sorted(training_states - lpg_states))

print("\nExtra in LPG:")
print(sorted(lpg_states - training_states))