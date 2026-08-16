import pandas as pd
import os

def main():
    input_path = "datasets/early_warning_training.csv"
    output_path = "datasets/early_warning_training_fixed.csv"
    
    if not os.path.exists(input_path):
        print(f"❌ Error: Could not find {input_path}")
        return

    print(f"Loading dataset from: {input_path}")
    df = pd.read_csv(input_path)

    print("\nColumns found in dataset:")
    print(df.columns.tolist())

    # 1. Identify Target column (Broadened search)
    target_cols = [col for col in df.columns if any(kw in col.lower() for kw in ['target', 'shortage', 'warning', 'label', 'class'])]
    
    if not target_cols:
        print("\n❌ Error: Could not automatically identify the target column.")
        print("Please look at the columns list above, find your target column name, and replace `target_col = target_cols[0]` in the code with `target_col = 'YOUR_EXACT_COLUMN_NAME'`.")
        return
        
    target_col = target_cols[0]
    print(f"\n✅ Identified target column: '{target_col}'")

    # 2. Sort data chronologically to ensure shifting works correctly
    df = df.sort_values(by=['State', 'Crop', 'Year']).reset_index(drop=True)

    # 3. Define columns
    identifier_cols = ['State', 'Crop', 'Year', target_col]
    feature_cols = [col for col in df.columns if col not in identifier_cols]

    print(f"\nShifting these features by 1 year to prevent leakage:")
    for col in feature_cols[:5]: # print first 5 to avoid clutter
        print(f" - {col}")
    print(f" - ... and {len(feature_cols) - 5} more.")

    # 4. Shift features by 1 year within each State-Crop group
    df_fixed = df.copy()
    df_fixed[feature_cols] = df.groupby(['State', 'Crop'])[feature_cols].shift(1)

    # 5. Drop the first year (2021) 
    initial_rows = len(df_fixed)
    df_fixed = df_fixed.dropna(subset=['Crop_Production'])
    final_rows = len(df_fixed)

    # 6. Save the fixed dataset
    df_fixed.to_csv(output_path, index=False)

    print("\n" + "=" * 70)
    print("✅ LEAKAGE FIXED SUCCESSFULLY")
    print("=" * 70)
    print(f"Original rows: {initial_rows}")
    print(f"Final rows (after dropping 2021): {final_rows}")
    print(f"Saved leak-free dataset to: {output_path}")
    
    # 7. Print the new trajectory to verify
    print("\nNew Trajectory for Andhra Pradesh - Maize (Notice how 2021 data moved to 2022!):")
    trace_df = df_fixed[(df_fixed['State'] == 'Andhra Pradesh') & (df_fixed['Crop'] == 'Maize')]
    display_cols = ['State', 'Crop', 'Year', 'Crop_Production', target_col]
    
    display_cols = [col for col in display_cols if col in trace_df.columns]
    print(trace_df[display_cols].to_string(index=False))

if __name__ == "__main__":
    main()