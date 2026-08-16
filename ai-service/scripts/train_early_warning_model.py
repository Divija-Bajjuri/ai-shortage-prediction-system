import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)

from xgboost import XGBClassifier


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATASET_FILE = (
    BASE_DIR
    / "datasets"
    / "early_warning_training.csv"
)

MODEL_DIR = BASE_DIR / "models"

MODEL_FILE = (
    MODEL_DIR
    / "early_warning_xgboost.pkl"
)

FEATURE_INFO_FILE = (
    MODEL_DIR
    / "early_warning_feature_info.pkl"
)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("TRAINING EARLY WARNING XGBOOST MODEL")
    print("=" * 70)


    # ========================================================
    # 1. LOAD DATASET
    # ========================================================

    print("\n1. Loading dataset...")

    df = pd.read_csv(DATASET_FILE)

    print("Dataset shape:", df.shape)

    print("\nColumns:")

    for column in df.columns:
        print(" -", column)


    # ========================================================
    # 2. BASIC VALIDATION
    # ========================================================

    print("\n2. Validating dataset...")

    required_columns = [
        "Crop",
        "State",
        "Year",
        "Crop_Area",
        "Crop_Production",
        "Crop_Yield",
        "Total_Arrival_Quantity",
        "Average_Modal_Price",
        "Population",
        "Disaster_Count",
        "Total_Deaths",
        "Total_Affected",
        "Total_Damage_USD",
        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth",
        "Shortage_Target"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + str(missing_columns)
        )

    print("Dataset validation: PASSED")


    # ========================================================
    # 3. TARGET DISTRIBUTION
    # ========================================================

    print("\n3. Target distribution...")

    print(
        df["Shortage_Target"]
        .value_counts()
        .sort_index()
    )

    print("\nTarget percentage:")

    print(
        (
            df["Shortage_Target"]
            .value_counts(normalize=True)
            .sort_index()
            * 100
        ).round(2)
    )


    # ========================================================
    # 4. CHECK TARGET BY YEAR
    # ========================================================

    print("\n4. Target distribution by year:")

    year_target = pd.crosstab(
        df["Year"],
        df["Shortage_Target"]
    )

    print(year_target)


    # ========================================================
    # 5. CHECK TARGET BY CROP
    # ========================================================

    print("\n5. Target distribution by crop:")

    crop_target = pd.crosstab(
        df["Crop"],
        df["Shortage_Target"]
    )

    print(crop_target)


    # ========================================================
    # 6. SORT CHRONOLOGICALLY
    # ========================================================

    print("\n6. Sorting data chronologically...")

    df = df.sort_values(
        "Year"
    ).reset_index(drop=True)


    # ========================================================
    # 7. DEFINE FEATURES AND TARGET
    # ========================================================

    print("\n7. Preparing features...")

    target_column = "Shortage_Target"

    feature_columns = [
        "Crop",
        "State",
        "Year",

        "Crop_Area",
        "Crop_Production",
        "Crop_Yield",

        "Total_Arrival_Quantity",
        "Average_Modal_Price",

        "Population",

        "Disaster_Count",
        "Total_Deaths",
        "Total_Affected",
        "Total_Damage_USD",

        "Production_Growth",
        "Price_Growth",
        "Arrival_Growth"
    ]

    X = df[
        feature_columns
    ].copy()

    # --------------------------------------------------------
    # IMPORTANT:
    #
    # Growth calculations can produce +inf or -inf when the
    # previous year's value is zero or extremely small.
    #
    # XGBoost/sklearn cannot process infinity.
    #
    # We convert infinity to NaN here.
    #
    # The numeric imputer below will then replace NaN values
    # using the median calculated from the training data.
    # --------------------------------------------------------

    X = X.replace(
        [np.inf, -np.inf],
        np.nan
    )

    print("\nMissing values after infinity cleaning:")

    missing_values = (
        X.isna()
        .sum()
        .sort_values(
            ascending=False
        )
    )

    print(missing_values)

    y = df[
        target_column
    ].astype(int)


    # ========================================================
    # 8. TIME-BASED TRAIN / TEST SPLIT
    # ========================================================

    print("\n8. Creating chronological train/test split...")

    # --------------------------------------------------------
    # Training:
    #
    # 2021
    # 2022
    #
    # Testing:
    #
    # 2023
    # 2024
    #
    # This simulates the real-world situation:
    #
    # Past data -> predict future data
    # --------------------------------------------------------

    TRAIN_YEARS = [2021, 2022]

    TEST_YEARS = [2023, 2024]

    train_mask = df["Year"].isin(
        TRAIN_YEARS
    )

    test_mask = df["Year"].isin(
        TEST_YEARS
    )

    X_train = X.loc[
        train_mask
    ].copy()

    y_train = y.loc[
        train_mask
    ].copy()

    X_test = X.loc[
        test_mask
    ].copy()

    y_test = y.loc[
        test_mask
    ].copy()


    print("\nTraining years:")

    print(
        sorted(
            X_train["Year"].unique()
        )
    )

    print(
        "Training rows:",
        len(X_train)
    )

    print("\nTest years:")

    print(
        sorted(
            X_test["Year"].unique()
        )
    )

    print(
        "Test rows:",
        len(X_test)
    )


    # ========================================================
    # 9. CHECK CLASS DISTRIBUTION
    # ========================================================

    print("\n9. Training target distribution:")

    print(
        y_train.value_counts()
        .sort_index()
    )

    print("\nTest target distribution:")

    print(
        y_test.value_counts()
        .sort_index()
    )


    if y_train.nunique() < 2:

        raise ValueError(
            "Training data contains only one target class. "
            "Cannot train classifier."
        )

    if y_test.nunique() < 2:

        raise ValueError(
            "Test data contains only one target class. "
            "Cannot calculate meaningful classification metrics."
        )


    # ========================================================
    # 10. IDENTIFY FEATURE TYPES
    # ========================================================

    print("\n10. Identifying feature types...")

    categorical_features = [
        "Crop",
        "State"
    ]

    numeric_features = [
        column
        for column in feature_columns
        if column not in categorical_features
    ]

    print("\nCategorical features:")

    print(categorical_features)

    print("\nNumeric features:")

    print(numeric_features)


    # ========================================================
    # 11. BUILD PREPROCESSING PIPELINE
    # ========================================================

    print("\n11. Creating preprocessing pipeline...")

    # --------------------------------------------------------
    # Categorical features:
    #
    # Missing values -> most frequent category
    # Categories -> one-hot encoding
    #
    # Numeric features:
    #
    # Missing values -> median
    # --------------------------------------------------------

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="most_frequent"
                )
            ),
            (
                "onehot",
                OneHotEncoder(
                    handle_unknown="ignore"
                )
            )
        ]
    )

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="median"
                )
            )
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                categorical_pipeline,
                categorical_features
            ),
            (
                "numeric",
                numeric_pipeline,
                numeric_features
            )
        ]
    )


    # ========================================================
    # 12. CALCULATE CLASS WEIGHT
    # ========================================================

    print("\n12. Calculating class imbalance weight...")

    negative_count = (
        y_train == 0
    ).sum()

    positive_count = (
        y_train == 1
    ).sum()

    if positive_count == 0:

        raise ValueError(
            "No positive shortage examples in training data."
        )

    scale_pos_weight = (
        negative_count
        / positive_count
    )

    print(
        "Negative samples:",
        negative_count
    )

    print(
        "Positive samples:",
        positive_count
    )

    print(
        "scale_pos_weight:",
        round(
            scale_pos_weight,
            3
        )
    )


    # ========================================================
    # 13. CREATE XGBOOST CLASSIFIER
    # ========================================================

    print("\n13. Creating XGBoost classifier...")

    model = XGBClassifier(

        n_estimators=300,

        max_depth=4,

        learning_rate=0.05,

        subsample=0.8,

        colsample_bytree=0.8,

        min_child_weight=3,

        reg_alpha=0.1,

        reg_lambda=1.0,

        objective="binary:logistic",

        eval_metric="logloss",

        scale_pos_weight=scale_pos_weight,

        random_state=42,

        n_jobs=-1
    )


    # ========================================================
    # 14. CREATE COMPLETE ML PIPELINE
    # ========================================================

    print("\n14. Building complete pipeline...")

    pipeline = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor
            ),
            (
                "model",
                model
            )
        ]
    )


    # ========================================================
    # 15. TRAIN MODEL
    # ========================================================

    print("\n15. Training XGBoost model...")

    pipeline.fit(
        X_train,
        y_train
    )

    print(
        "Training completed successfully."
    )


    # ========================================================
    # 16. GENERATE PREDICTIONS
    # ========================================================

    print("\n16. Generating predictions...")

    y_pred = pipeline.predict(
        X_test
    )

    y_probability = pipeline.predict_proba(
        X_test
    )[:, 1]


    # ========================================================
    # 17. MODEL EVALUATION
    # ========================================================

    print("\n" + "=" * 70)
    print("MODEL EVALUATION")
    print("=" * 70)

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    roc_auc = roc_auc_score(
        y_test,
        y_probability
    )

    pr_auc = average_precision_score(
        y_test,
        y_probability
    )


    print(
        f"\nAccuracy:  {accuracy:.4f}"
    )

    print(
        f"Precision: {precision:.4f}"
    )

    print(
        f"Recall:    {recall:.4f}"
    )

    print(
        f"F1 Score:  {f1:.4f}"
    )

    print(
        f"ROC-AUC:   {roc_auc:.4f}"
    )

    print(
        f"PR-AUC:    {pr_auc:.4f}"
    )


    # ========================================================
    # 18. CONFUSION MATRIX
    # ========================================================

    print("\nConfusion Matrix:")

    cm = confusion_matrix(
        y_test,
        y_pred
    )

    print(cm)


    # ========================================================
    # 19. CLASSIFICATION REPORT
    # ========================================================

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            y_pred,
            zero_division=0
        )
    )


    # ========================================================
    # 20. SHOW PREDICTIONS
    # ========================================================

    results = X_test[
        [
            "Crop",
            "State",
            "Year"
        ]
    ].copy()

    results["Actual"] = y_test.values

    results["Predicted"] = y_pred

    results["Shortage_Probability"] = (
        y_probability
    )

    results["Risk_Level"] = pd.cut(
        y_probability,
        bins=[
            -np.inf,
            0.33,
            0.66,
            np.inf
        ],
        labels=[
            "Low",
            "Medium",
            "High"
        ]
    )

    print("\nSample predictions:")

    print(
        results.head(20).to_string(
            index=False
        )
    )


    # ========================================================
    # 21. FEATURE IMPORTANCE
    # ========================================================

    print("\n17. Calculating feature importance...")

    fitted_preprocessor = (
        pipeline
        .named_steps[
            "preprocessor"
        ]
    )

    fitted_model = (
        pipeline
        .named_steps[
            "model"
        ]
    )

    feature_names = (
        fitted_preprocessor
        .get_feature_names_out()
    )

    importances = (
        fitted_model
        .feature_importances_
    )

    feature_importance = pd.DataFrame({

        "Feature": feature_names,

        "Importance": importances

    })

    feature_importance = (
        feature_importance
        .sort_values(
            "Importance",
            ascending=False
        )
        .reset_index(drop=True)
    )

    print("\nTop 20 feature importance:")

    print(
        feature_importance
        .head(20)
        .to_string(index=False)
    )


    # ========================================================
    # 22. SAVE MODEL
    # ========================================================

    print("\n18. Saving model...")

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        pipeline,
        MODEL_FILE
    )

    print(
        "Model saved to:"
    )

    print(
        MODEL_FILE
    )


    # ========================================================
    # 23. SAVE FEATURE INFORMATION
    # ========================================================

    feature_information = {

        "feature_columns":
            feature_columns,

        "categorical_features":
            categorical_features,

        "numeric_features":
            numeric_features,

        "train_years":
            TRAIN_YEARS,

        "test_years":
            TEST_YEARS,

        "risk_thresholds": {

            "low":
                0.33,

            "medium":
                0.66
        },

        "metrics": {

            "accuracy":
                float(accuracy),

            "precision":
                float(precision),

            "recall":
                float(recall),

            "f1":
                float(f1),

            "roc_auc":
                float(roc_auc),

            "pr_auc":
                float(pr_auc)
        }
    }

    joblib.dump(
        feature_information,
        FEATURE_INFO_FILE
    )

    print(
        "Feature information saved to:"
    )

    print(
        FEATURE_INFO_FILE
    )


    # ========================================================
    # 24. FINISH
    # ========================================================

    print("\n" + "=" * 70)
    print("EARLY WARNING MODEL TRAINING COMPLETE")
    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()