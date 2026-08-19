import pandas as pd

# Load the cleaned dataset
df = pd.read_csv('datasets/early_warning_training.csv')

# Sort to ensure chronological order per crop and state
df = df.sort_values(['State', 'Crop', 'Year'])

# Create a new column: Shift the shortage target up by one row
# This means the 2023 row will now contain the 2024 shortage target
df['Next_Year_Shortage'] = df.groupby(['State', 'Crop'])['Shortage_Target'].shift(-1)

# Drop rows where we don't have a next year to predict (e.g., 2024 rows, since we don't know 2025 yet)
df_lagged = df.dropna(subset=['Next_Year_Shortage']).copy()

# Ensure the new target is an integer
df_lagged['Next_Year_Shortage'] = df_lagged['Next_Year_Shortage'].astype(int)

# Drop the old concurrent target so the model doesn't cheat
df_lagged = df_lagged.drop(columns=['Shortage_Target'])

# Save the new strict early-warning dataset
df_lagged.to_csv('datasets/early_warning_training_lagged.csv', index=False)

print(f"Data leakage fixed! Dataset reduced from {len(df)} to {len(df_lagged)} rows.")
print("\nHere is how 2023 predicts 2024:")
print(df_lagged[['State', 'Crop', 'Year', 'Crop_Production', 'Next_Year_Shortage']].head(3))