import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from xgboost import XGBClassifier
import joblib
import os

print("🤖 Loading model-ready dataset...")
df = pd.read_csv("datasets/model_ready_training.csv")

# 1. Select our features (X) and target label (y)
# We drop identifier metrics that trivially leak the threshold answers
features_to_drop = [
    'Shortage_Target', 'Year', 'Low_Supply_Threshold', 'High_Price_Threshold', 
    'Total_Arrival_Quantity', 'Average_Modal_Price'
]
X = df.drop(columns=features_to_drop)
y = df['Shortage_Target']

print("📊 Encoding categorical columns (Crop, State, Season)...")
X_encoded = pd.get_dummies(X, columns=['Crop', 'State', 'Season'], drop_first=True)

# 2. Split into train and test sets
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y, test_size=0.2, random_state=42, stratify=y)

print(f"📈 Training set size: {X_train.shape[0]} samples | Testing set size: {X_test.shape[0]} samples")

# 3. Initialize and train the XGBoost Classifier
print("🚀 Training the XGBoost Prediction Engine...")
model = XGBClassifier(
    n_estimators=100,
    max_depth=4,
    learning_rate=0.05,
    random_state=42,
    eval_metric='logloss'
)

model.fit(X_train, y_train)

# 4. Evaluate predictions
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("\n🎯 --- MODEL EVALUATION METRICS ---")
print(f"Overall Accuracy: {accuracy * 100:.2f}%")
print("\nDetailed Performance Report:")
print(classification_report(y_test, y_pred))

# 5. Save the trained model assets
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/xgboost_shortage_model.pkl")
# Save the feature columns layout so the web service/app API can align future user inputs exactly
joblib.dump(list(X_encoded.columns), "models/model_features.pkl")

print("💾 Model engine assets successfully saved to 'models/' directory!")