import pandas as pd
import os

def find_dataset(filename):
    """Recursively search for the dataset in the current and parent directories."""
    # Search in current directory (ai-service) and one level up
    for search_dir in ['.', '..']:
        for root, dirs, files in os.walk(search_dir):
            if filename in files:
                return os.path.join(root, filename)
    return None

def main():
    filename = "early_warning_training.csv"
    file_path = find_dataset(filename)
            
    if not file_path:
        print(f"❌ Error: Could not find {filename} anywhere in the project directories.")
        print("Please check where this file is saved and update the script manually.")
        return

    print(f"✅ Found dataset at: {file_path}")
    df = pd.read_csv(file_path)

    print("\n" + "=" * 70)
    print("TEMPORAL ALIGNMENT & LEAKAGE VERIFICATION")
    print("=" * 70)

    # 1. Identify Year columns
    year_cols = [col for col in df.columns if 'year' in col.lower() or col == 'Year']
    print(f"\n🔹 Year columns found: {year_cols}")
    
    if year_cols:
        for col in year_cols:
            print(f"\nDistribution for '{col}':")
            print(df[col].value_counts().sort_index().to_string())

    # 2. Identify Target column
    target_cols = [col for col in df.columns if col.lower() in ['target', 'shortage', 'is_shortage']]
    target_col = target_cols[0] if target_cols else None
    
    # 3. Trace a specific Crop-State trajectory
    print("\n" + "-" * 70)
    print("🔹 TRAJECTORY TRACER: Spot-checking for temporal leakage")
    print("-" * 70)
    
    if 'State' in df.columns and 'Crop' in df.columns:
        # Pick the most frequent State-Crop combination to ensure we have all years
        combo_counts = df.groupby(['State', 'Crop']).size().reset_index(name='count')
        top_combo = combo_counts.sort_values('count', ascending=False).iloc[0]
        
        sample_state = top_combo['State']
        sample_crop = top_combo['Crop']
        
        print(f"Tracing data for: State = '{sample_state}', Crop = '{sample_crop}'")
        
        # Filter and sort
        trace_df = df[(df['State'] == sample_state) & (df['Crop'] == sample_crop)].copy()
        if year_cols:
            trace_df = trace_df.sort_values(by=year_cols[0])
            
        # Select columns to display
        display_cols = ['State', 'Crop'] + year_cols
        
        # Add core features if they exist
        core_features = [
            'Crop_Production', 'Crop_Yield', 'Total_Arrival_Quantity', 
            'Average_Modal_Price', 'Production_Growth', 'Price_Growth'
        ]
        
        for feat in core_features:
            if feat in df.columns:
                display_cols.append(feat)
                
        if target_col:
            display_cols.append(target_col)
            
        # Print the timeline
        print("\nTrajectory over time (Check carefully!):")
        print(trace_df[display_cols].to_string(index=False))
        
        print("\n" + "=" * 70)
        print("HOW TO READ THIS OUTPUT:")
        print("1. If your target is 'Year = 2022' (Predicting 2022 shortage).")
        print("2. The 'Crop_Production' and 'Average_Modal_Price' on that SAME ROW must be from 2021.")
        print("3. Check your raw datasets. If the 2022 row contains 2022's actual production, YOU HAVE LEAKAGE.")
        print("=" * 70)

    else:
        print("⚠️ Could not find 'State' and 'Crop' columns to run the trajectory tracer.")


if __name__ == "__main__":
    main()