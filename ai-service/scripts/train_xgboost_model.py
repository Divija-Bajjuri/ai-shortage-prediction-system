import pandas as pd
import joblib
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from xgboost import XGBRegressor


print("=" * 60)
print("Loading Dataset")
print("=" * 60)

df = pd.read_csv("datasets/final_ml_features.csv")

print("Rows :", len(df))
print("Columns :", len(df.columns))


# -------------------------------
# Target
# -------------------------------

target = "Shortage_Risk"

X = df.drop(columns=[target])
y = df[target]


# -------------------------------
# Column Types
# -------------------------------

categorical_cols = X.select_dtypes(
    include=["object"]
).columns.tolist()

numerical_cols = X.select_dtypes(
    exclude=["object"]
).columns.tolist()


print("\nCategorical Columns")
print(categorical_cols)

print("\nNumerical Columns")
print(numerical_cols)


# -------------------------------
# Preprocessing
# -------------------------------

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        (
            "onehot",
            OneHotEncoder(handle_unknown="ignore")
        )
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            numeric_transformer,
            numerical_cols
        ),
        (
            "cat",
            categorical_transformer,
            categorical_cols
        )
    ]
)


# -------------------------------
# Train/Test Split
# -------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)


# -------------------------------
# XGBoost Model
# -------------------------------

model = XGBRegressor(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="reg:squarederror",
    random_state=42
)


pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


print("\nTraining XGBoost Model...")

pipeline.fit(X_train, y_train)

print("Training Complete")


# -------------------------------
# Predictions
# -------------------------------

predictions = pipeline.predict(X_test)


mae = mean_absolute_error(
    y_test,
    predictions
)

rmse = np.sqrt(
    mean_squared_error(
        y_test,
        predictions
    )
)
r2 = r2_score(
    y_test,
    predictions
)


print("\nModel Performance")
print("-" * 40)

print(f"MAE  : {mae:.3f}")
print(f"RMSE : {rmse:.3f}")
print(f"R²   : {r2:.3f}")


# -------------------------------
# Save Model
# -------------------------------

joblib.dump(
    pipeline,
    "models/xgboost_shortage_model.pkl"
)

print("\nModel Saved Successfully")
print("models/xgboost_shortage_model.pkl")