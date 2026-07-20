import pandas as pd
import numpy as np

print("📈 Loading the full feature set (Production + Weather + Disasters + Population)...")
df = pd.read_csv("datasets/training_final.csv")

# Clean whitespace
df['Crop'] = df['Crop'].str.strip()
df['State'] = df['State'].str.strip()

print("🛠️ Calculating crop-specific scarcity thresholds...")

# Identify thresholds across overall crop markets
crop_thresholds = df.groupby('Crop').agg({
    'Total_Arrival_Quantity': lambda x: np.percentile(x, 30),  # Bottom 30% supply
    'Average_Modal_Price': lambda x: np.percentile(x, 70)      # Top 30% price
}).rename(columns={
    'Total_Arrival_Quantity': 'Low_Supply_Threshold',
    'Average_Modal_Price': 'High_Price_Threshold'
})

df = pd.merge(df, crop_thresholds, on='Crop', how='left')

print("🏷️ Formulating target Shortage labels...")
# Flag shortage (1) if low supply OR high price
df['Shortage_Target'] = np.where(
    (df['Total_Arrival_Quantity'] <= df['Low_Supply_Threshold']) | 
    (df['Average_Modal_Price'] >= df['High_Price_Threshold']),
    1, 
    0
)

# --- Feature Ratios ---
df['Production_Per_Capita'] = df['Crop_Production'] / (df['Population'] + 1e-5)
df['Yield_Per_Area'] = df['Crop_Yield'] / (df['Crop_Area'] + 1e-5)

print("\n📊 Shortage Class Distribution:")
print(df['Shortage_Target'].value_counts())

# Save model-ready dataset
df.to_csv("datasets/model_ready_final.csv", index=False)
print("\n💾 File saved: 'datasets/model_ready_final.csv'")