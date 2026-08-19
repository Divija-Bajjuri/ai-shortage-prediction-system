import pandas as pd
import xgboost as xgb
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

# 1. Load data and isolate the 2023 test set
df = pd.read_csv('datasets/early_warning_training_lagged.csv')
test = df[df['Year'] == 2023]
drop_cols = ['Crop', 'State', 'Year', 'Next_Year_Shortage']
X_test = test.drop(columns=drop_cols)
y_test = test['Next_Year_Shortage']

# 2. Load the production model
model = xgb.XGBClassifier()
model.load_model('models/xgboost_early_warning_v2.json')

# 3. Get probabilities instead of absolute 0/1 predictions
y_prob = model.predict_proba(X_test)[:, 1]

print("--- THRESHOLD OPTIMIZATION (Predicting 2024) ---")
print(f"Total Actual Shortages in 2024 Test Set: {sum(y_test)}")
print("-" * 55)

# 4. Test different probability thresholds
for threshold in [0.20, 0.30, 0.40, 0.50]:
    # If probability >= threshold, predict Shortage (1)
    y_pred_custom = (y_prob >= threshold).astype(int)
    
    p = precision_score(y_test, y_pred_custom, zero_division=0)
    r = recall_score(y_test, y_pred_custom, zero_division=0)
    f1 = f1_score(y_test, y_pred_custom, zero_division=0)
    cm = confusion_matrix(y_test, y_pred_custom)
    
    missed = cm[1][0]  # False Negatives (Shortages we failed to predict)
    false_alarms = cm[0][1] # False Positives (Predicted shortage, but none happened)
    
    print(f"Threshold {threshold:.2f} (Alert at {threshold*100}% certainty)")
    print(f"  Recall:       {r:.4f} -> Missed Shortages: {missed}")
    print(f"  Precision:    {p:.4f} -> False Alarms:   {false_alarms}")
    print(f"  F1 Score:     {f1:.4f}")
    print("-" * 55)