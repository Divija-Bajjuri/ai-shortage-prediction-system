import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# --------------------------------------------------
# Load Dataset
# --------------------------------------------------

DATASET = "datasets/final_ml_features.csv"

print("=" * 60)
print("Loading Dataset")
print("=" * 60)

df = pd.read_csv(DATASET)

print(f"Rows : {len(df)}")
print(f"Columns : {len(df.columns)}")

# --------------------------------------------------
# Remove rows without target
# --------------------------------------------------

df = df.dropna(subset=["Shortage_Risk"])

# --------------------------------------------------
# Features
# --------------------------------------------------

TARGET = "Shortage_Risk"

X = df.drop(columns=[TARGET])
y = df[TARGET]

# --------------------------------------------------
# Numerical and Categorical Columns
# --------------------------------------------------

categorical_columns = X.select_dtypes(include=["object"]).columns.tolist()

numerical_columns = X.select_dtypes(exclude=["object"]).columns.tolist()

print("\nCategorical Columns")
print(categorical_columns)

print("\nNumerical Columns")
print(numerical_columns)

# --------------------------------------------------
# Preprocessing
# --------------------------------------------------

numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numerical_columns),
        ("cat", categorical_transformer, categorical_columns)
    ]
)

# --------------------------------------------------
# Model
# --------------------------------------------------

model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", model)
])

# --------------------------------------------------
# Train/Test Split
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTraining Model...")

pipeline.fit(X_train, y_train)

print("Training Complete")

# --------------------------------------------------
# Evaluation
# --------------------------------------------------

predictions = pipeline.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = mse ** 0.5
r2 = r2_score(y_test, predictions)

print("\nModel Performance")
print("-" * 40)

print(f"MAE  : {mae:.3f}")
print(f"RMSE : {rmse:.3f}")
print(f"R²   : {r2:.3f}")

# --------------------------------------------------
# Save Model
# --------------------------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(
    pipeline,
    "models/shortage_prediction_model.pkl"
)

print("\nModel Saved Successfully")
print("models/shortage_prediction_model.pkl")