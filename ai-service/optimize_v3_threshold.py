import pandas as pd
import xgboost as xgb

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score
)


DATASET_PATH = "datasets/early_warning_training.csv"
MODEL_PATH = "models/xgboost_early_warning_v3.json"


# Load dataset
df = pd.read_csv(DATASET_PATH)

# Same chronological split used during training
test = df[df["Year"] == 2023].copy()

drop_cols = [
    "Crop",
    "State",
    "Year",
    "Shortage_Target"
]

X_test = test.drop(columns=drop_cols)
y_test = test["Shortage_Target"]

# Clean invalid values
X_test = X_test.replace(
    [float("inf"), float("-inf")],
    float("nan")
)

# Load model
model = xgb.XGBClassifier()
model.load_model(MODEL_PATH)

# Probability predictions
probabilities = model.predict_proba(X_test)[:, 1]


print("=" * 70)
print("V3 THRESHOLD OPTIMIZATION")
print("=" * 70)

print(f"\nTest rows: {len(test)}")
print(f"Actual shortages: {int(y_test.sum())}")

thresholds = [
    0.10,
    0.15,
    0.20,
    0.25,
    0.30,
    0.35,
    0.40,
    0.45,
    0.50
]

print("\nThreshold comparison:")
print("-" * 70)

for threshold in thresholds:

    predictions = (
        probabilities >= threshold
    ).astype(int)

    precision = precision_score(
        y_test,
        predictions,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        zero_division=0
    )

    missed = int(
        ((y_test == 1) & (predictions == 0)).sum()
    )

    false_alarms = int(
        ((y_test == 0) & (predictions == 1)).sum()
    )

    print(
        f"Threshold={threshold:.2f} | "
        f"Precision={precision:.4f} | "
        f"Recall={recall:.4f} | "
        f"F1={f1:.4f} | "
        f"Missed={missed} | "
        f"False Alarms={false_alarms}"
    )


print("\n" + "=" * 70)
print("DONE")
print("=" * 70)