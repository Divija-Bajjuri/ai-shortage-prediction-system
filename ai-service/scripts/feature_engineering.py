import pandas as pd
import numpy as np

print("📈 Loading the unified final features...")
df = pd.read_csv("datasets/final_training_features.csv")

# Clean up any potential white spaces in categorical metrics
df['Crop'] = df['Crop'].str.strip()
df['State'] = df['State'].str.strip()

print("🛠️ Calculating crop-specific scarcity thresholds...")

# Calculate thresholds across the entire crop market to identify anomalies
crop_thresholds = df.groupby('Crop').agg({
    'Total_Arrival_Quantity': lambda x: np.percentile(x, 30),  # Bottom 30% of supply
    'Average_Modal_Price': lambda x: np.percentile(x, 70)      # Top 30% of highest prices
}).rename(columns={
    'Total_Arrival_Quantity': 'Low_Supply_Threshold',
    'Average_Modal_Price': 'High_Price_Threshold'
})

# Merge thresholds back
df = pd.merge(df, crop_thresholds, on='Crop', how='left')

print("🏷️ Formulating target Shortage labels using market percentiles...")

# Flag a shortage if supply is unusually low OR price is unusually high for that crop
df['Shortage_Target'] = np.where(
    (df['Total_Arrival_Quantity'] <= df['Low_Supply_Threshold']) | 
    (df['Average_Modal_Price'] >= df['High_Price_Threshold']),
    1, 
    0
)

# --- ML Engineered Features ---
df['Yield_Per_Area'] = df['Crop_Yield'] / (df['Crop_Area'] + 1e-5)
df['Supply_to_Rainfall_Ratio'] = df['Total_Arrival_Quantity'] / (df['Avg_rainfall'] + 1e-5)

print("\n📊 New Shortage Class Distribution:")
distribution = df['Shortage_Target'].value_counts()
print(distribution)

# Save the finalized model-ready dataset
df.to_csv("datasets/model_ready_training.csv", index=False)
print("\n💾 Model-ready feature file saved: 'datasets/model_ready_training.csv'")