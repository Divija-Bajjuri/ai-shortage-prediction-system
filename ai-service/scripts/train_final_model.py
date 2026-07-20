
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from xgboost import XGBClassifier
import joblib
import os

print("🤖 Loading finalized dataset (Production + Weather + Disasters + Population)...")
df = pd.read_csv("datasets/model_ready_final.csv")

# 1. Select features (X) and target label (y)
# Drop direct threshold leak targets & identifiers
features_to_drop = [
    'Shortage_Target', 'Year', 'Low_Supply_Threshold', 'High_Price_Threshold', 
    'Total_Arrival_Quantity', 'Average_Modal_Price'
]

# Ensure we drop only existing columns
drop_cols = [col for col in features_to_drop if col in df.columns]
X = df.drop(columns=drop_cols)
y = df['Shortage_Target']

print("📊 One-hot encoding categorical variables (Crop, State, Season)...")
categorical_cols = [col for col in ['Crop', 'State', 'Season'] if col in X.columns]
X_encoded = pd.get_dummies(X, columns=categorical_cols, drop_first=True)

# 2. Stratified train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X_encoded, y, test_size=0.2, random_state=42, stratify=y
)

print(f"📈 Training set size: {X_train.shape[0]} samples | Testing set size: {X_test.shape[0]} samples")

# 3. Train XGBoost Classifier
print("🚀 Training the updated XGBoost Shortage Prediction Model...")
model = XGBClassifier(
    n_estimators=100,
    max_depth=4,
    learning_rate=0.05,
    random_state=42,
    eval_metric='logloss'
)

model.fit(X_train, y_train)

# 4. Model Evaluation
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("\n🎯 --- MODEL EVALUATION METRICS ---")
print(f"Overall Accuracy: {accuracy * 100:.2f}%")
print("\nDetailed Performance Report:")
print(classification_report(y_test, y_pred))

# 5. Save updated artifacts
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/xgboost_shortage_model.pkl")
joblib.dump(list(X_encoded.columns), "models/model_features.pkl")

print("💾 Model and feature column schema successfully saved to 'models/'!")