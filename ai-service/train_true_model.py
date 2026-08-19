import pandas as pd
import xgboost as xgb
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import os

# 1. Load the correctly lagged dataset
df = pd.read_csv('datasets/early_warning_training_lagged.csv')

# 2. Chronological Split (The proper way to test an early warning system)
# Train on data from 2021 & 2022 (predicting 2022 & 2023 shortages)
train = df[df['Year'] <= 2022]
# Test on data from 2023 (predicting the 2024 shortages)
test = df[df['Year'] == 2023] 

# 3. Separate features and target
# Drop identifiers and the target column to isolate the training features
drop_cols = ['Crop', 'State', 'Year', 'Next_Year_Shortage']
X_train = train.drop(columns=drop_cols)
y_train = train['Next_Year_Shortage']

X_test = test.drop(columns=drop_cols)
y_test = test['Next_Year_Shortage']

# 4. Initialize and train the XGBoost model
model = xgb.XGBClassifier(
    n_estimators=100,
    learning_rate=0.1,
    max_depth=4,
    random_state=42,
    eval_metric='logloss'
)
model.fit(X_train, y_train)

# 5. Make predictions on the unseen 2023 data
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

# 6. Evaluate the TRUE performance
print("--- TRUE EARLY-WARNING METRICS (Predicting 2024 using 2023 data) ---")
print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision: {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1 Score:  {f1_score(y_test, y_pred, zero_division=0):.4f}")
try:
    print(f"ROC-AUC:   {roc_auc_score(y_test, y_prob):.4f}")
except Exception as e:
    print("ROC-AUC: Not enough classes in test set to calculate.")

# 7. Save the production-ready model
os.makedirs('models', exist_ok=True)
model.save_model('models/xgboost_early_warning_v2.json')
print("\nSuccess: Real-world model saved to models/xgboost_early_warning_v2.json")