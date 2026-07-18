
import pandas as pd

# Load the current datasets
try:
    agmarknet = pd.read_csv("datasets/agmarknet_cleaned.csv")
    rainfall = pd.read_csv("datasets/rainfall_2021_2025.csv")
    crop = pd.read_csv("datasets/crop_production_2021_2025.csv")
    
    print("--- Dataset State Summary ---")
    print(f"Agmarknet Unique States: {agmarknet['State/UT'].nunique()}")
    print(f"Rainfall Unique States: {rainfall['State'].nunique()}")
    print(f"Crop Production Unique States: {crop['State'].nunique()}")
    
    print("\n--- Sample Agmarknet States ---")
    print(sorted(agmarknet["State/UT"].dropna().astype(str).unique()[:10]))
    
    print("\n--- Sample Rainfall States ---")
    print(sorted(rainfall["State"].dropna().astype(str).unique()[:10]))
    
    print("\n--- Sample Crop States ---")
    print(sorted(crop["State"].dropna().astype(str).unique()[:10]))

except FileNotFoundError as e:
    print(f"Error: Could not find one of the files. Details: {e}")
except KeyError as e:
    print(f"Error: Column name mismatch. Details missing column: {e}")