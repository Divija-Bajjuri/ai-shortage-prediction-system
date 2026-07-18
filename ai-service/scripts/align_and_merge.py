import pandas as pd

print("🚀 Starting dataset alignment and cleaning process...")

# 1. Load the datasets
agmarknet = pd.read_csv("datasets/agmarknet_cleaned.csv")
rainfall = pd.read_csv("datasets/rainfall_2021_2025.csv")
crop = pd.read_csv("datasets/crop_production_2021_2025.csv")

# 2. Clean Agmarknet from the footer notes we found
garbage_rows = [
    "Note:", 
    "Weighted Average Price = ∑(arrival quantity * modal price) /∑arrival quantity"
]
agmarknet = agmarknet[~agmarknet["State/UT"].isin(garbage_rows)]
agmarknet = agmarknet.dropna(subset=["State/UT"])

# 3. Create a standardized mapping dictionary for State names
# We'll normalize everything to match the clean "Crop Production" standard
state_mapping = {
    "Chattisgarh": "Chhattisgarh",
    "Keralam": "Kerala",
    "NCT of Delhi": "Delhi",
    "Pondicherry": "Puducherry",
    "Andaman & Nicobar": "Andaman And Nicobar Islands",
    "Dadra & Nagar Haveli": "Dadra And Nagar Haveli",
    "Jammu & Kashmir": "Jammu And Kashmir"
}

# Apply mappings
agmarknet["State/UT"] = agmarknet["State/UT"].replace(state_mapping)
rainfall["State"] = rainfall["State"].replace(state_mapping)
crop["State"] = crop["State"].replace(state_mapping)

# Rename columns to match exactly for a smooth merge
agmarknet.rename(columns={"State/UT": "State"}, inplace=True)

# 4. Standardize Crop/Commodity Names across Agmarknet and Crop Production
# Agmarknet has variations like 'Paddy(Common)' and 'Rice'
# Let's map Agmarknet variations to match standard targets
commodity_mapping = {
    "Paddy(Common)": "Rice",
    "Paddy(Basmati)": "Rice",
    "Broken Rice": "Rice",
    "Beaten Rice": "Rice"
}
agmarknet["Commodity"] = agmarknet["Commodity"].replace(commodity_mapping)

print("✅ State and commodity names standardized.")
print(f"Cleaned Agmarknet States: {agmarknet['State'].nunique()}")
print(f"Cleaned Rainfall States: {rainfall['State'].nunique()}")
print(f"Cleaned Crop Production States: {crop['State'].nunique()}")

# 5. Let's see the direct intersection of active states now
common_states = set(agmarknet["State"]).intersection(set(rainfall["State"])).intersection(set(crop["State"]))
print(f"\n✨ Perfect match! We have {len(common_states)} fully overlapping states across all 3 datasets.")

# Save the standardized individual sets first before running features next turn
agmarknet.to_csv("datasets/agmarknet_standardized.csv", index=False)
rainfall.to_csv("datasets/rainfall_standardized.csv", index=False)
crop.to_csv("datasets/crop_standardized.csv", index=False)
print("💾 Standardized datasets saved to 'datasets/' directory!")