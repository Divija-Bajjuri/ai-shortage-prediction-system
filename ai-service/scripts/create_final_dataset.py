import pandas as pd
import re

print("🔄 Loading standardized data layers...")
agmarknet = pd.read_csv("datasets/agmarknet_standardized.csv")
rainfall = pd.read_csv("datasets/rainfall_standardized.csv")
crop_wide = pd.read_csv("datasets/crop_standardized.csv")

# --- 1. RESHAPE CROP PRODUCTION FROM WIDE TO LONG ---
print("🏗️ Reshaping Crop Production data layer to row-by-row Year format...")

crop_long_list = []

# Loop through each year pair present in your columns
year_pairs = [("2021-22", 2021), ("2022-23", 2022), ("2023-24", 2023), ("2024-25", 2024), ("2025-26", 2025)]

for suffix, target_year in year_pairs:
    area_col = f"Area-{suffix}"
    prod_col = f"Production-{suffix}"
    yield_col = f"Yield-{suffix}"
    
    # Verify these columns actually exist in the file
    if area_col in crop_wide.columns and prod_col in crop_wide.columns and yield_col in crop_wide.columns:
        # Pull out static identifiers + the columns for this specific year
        temp_df = crop_wide[['Crop', 'State', 'Season', area_col, prod_col, yield_col]].copy()
        
        # Rename them to uniform feature names
        temp_df.columns = ['Crop', 'State', 'Season', 'Crop_Area', 'Crop_Production', 'Crop_Yield']
        
        # Assign the clean numeric year matching our other datasets
        temp_df['Year'] = target_year
        crop_long_list.append(temp_df)

# Combine all years back into a single long dataframe
crop = pd.concat(crop_long_list, ignore_index=True)
print(f"✅ Crop Production reshaped successfully. Rows generated: {len(crop)}")

# --- 2. CLEAN & AGGREGATE RAINFALL BY STATE AND YEAR ---
print("📊 Aggregating District-level Rainfall to State-Year levels...")
# Since rainfall has 'District' and 'Date', we calculate the average annual rainfall per State per Year
rainfall_grouped = rainfall.groupby(['State', 'Year'], as_index=False)['Avg_rainfall'].mean()

# --- 3. CLEAN & AGGREGATE AGMARKNET MARKET DATA ---
print("📊 Aggregating Agmarknet details by State, Commodity, and Year...")

# Safely cast Agmarknet Year
agmarknet = agmarknet.dropna(subset=['Year'])
agmarknet['Year'] = pd.to_numeric(agmarknet['Year'], errors='coerce').fillna(0).astype(int)
agmarknet = agmarknet[agmarknet['Year'] > 0]

# Dynamically find arrival and price metrics
arrival_col = [col for col in agmarknet.columns if 'Arrival Quantity' in col][0]
price_col = [col for col in agmarknet.columns if 'Modal Price' in col][0]

agmarknet_grouped = agmarknet.groupby(['State', 'Commodity', 'Year'], as_index=False).agg({
    arrival_col: 'sum',
    price_col: 'mean'
}).rename(columns={
    arrival_col: 'Total_Arrival_Quantity',
    price_col: 'Average_Modal_Price'
})

# --- 4. EXECUTE THE UNIFIED MASTER MERGE ---
print("🔀 Merging all datasets together...")

# Step A: Merge Crop Production and Rainfall on State & Year
merged_features = pd.merge(crop, rainfall_grouped, on=['State', 'Year'], how='inner')

# Step B: Merge with Agmarknet on State, Year, and Crop/Commodity name
final_dataset = pd.merge(
    merged_features, 
    agmarknet_grouped, 
    left_on=['State', 'Year', 'Crop'], 
    right_on=['State', 'Year', 'Commodity'], 
    how='inner'
)

# Clean up redundant columns from the merge mapping
if 'Commodity' in final_dataset.columns:
    final_dataset.drop(columns=['Commodity'], inplace=True)

# --- 5. FILTER TO CORE VERSION 1 CROPS ---
core_crops = ['Rice', 'Wheat', 'Maize', 'Bajra(Pearl Millet/Cumbu)', 'Jowar(Sorghum)', 'Ragi(Finger Millet)']
final_dataset = final_dataset[final_dataset['Crop'].isin(core_crops)]

print(f"\n✨ Success! All data layers unified.")
print(f"Final Feature Matrix Shape: {final_dataset.shape}")
print("\nAvailable Training Columns:")
print(list(final_dataset.columns))

# Save the unified dataset
final_dataset.to_csv("datasets/final_training_features.csv", index=False)
print("\n💾 File saved to 'datasets/final_training_features.csv'!")