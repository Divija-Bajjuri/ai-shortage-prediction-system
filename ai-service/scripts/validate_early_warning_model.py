import pandas as pd
import numpy as np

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


# ============================================================
# FEATURE CONFIGURATION
# ============================================================

FEATURE_COLUMNS = [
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


CATEGORICAL_FEATURES = [
    "Crop",
    "State"
]


NUMERIC_FEATURES = [
    column
    for column in FEATURE_COLUMNS
    if column not in CATEGORICAL_FEATURES
]


TARGET_COLUMN = "Shortage_Target"


# ============================================================
# LOAD DATA
# ============================================================

def load_dataset():

    print("\nLoading dataset...")

    df = pd.read_csv(
        DATASET_FILE
    )

    print(
        "Dataset shape:",
        df.shape
    )

    # Replace infinite values with NaN.
    #
    # Growth calculations can produce infinity when
    # the previous year's value is zero.
    #
    # The imputer will handle these NaN values later.

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    df = df.sort_values(
        "Year"
    ).reset_index(
        drop=True
    )

    return df


# ============================================================
# CREATE MODEL
# ============================================================

def create_model(y_train):

    # --------------------------------------------------------
    # Calculate class imbalance.
    # --------------------------------------------------------

    negative_count = (
        y_train == 0
    ).sum()

    positive_count = (
        y_train == 1
    ).sum()

    if positive_count == 0:

        raise ValueError(
            "Training data contains no positive shortage cases."
        )

    scale_pos_weight = (
        negative_count
        / positive_count
    )

    # --------------------------------------------------------
    # Categorical preprocessing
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

    # --------------------------------------------------------
    # Numeric preprocessing
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Combine preprocessing
    # --------------------------------------------------------

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                categorical_pipeline,
                CATEGORICAL_FEATURES
            ),
            (
                "numeric",
                numeric_pipeline,
                NUMERIC_FEATURES
            )
        ]
    )

    # --------------------------------------------------------
    # XGBoost
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Complete pipeline
    # --------------------------------------------------------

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

    return pipeline


# ============================================================
# EVALUATE ONE WALK-FORWARD SPLIT
# ============================================================

def evaluate_split(
    df,
    train_years,
    test_year
):

    print("\n")
    print("=" * 70)

    print(
        f"TRAIN: {train_years}  ->  TEST: {test_year}"
    )

    print("=" * 70)


    # ========================================================
    # SELECT DATA
    # ========================================================

    train_mask = df[
        "Year"
    ].isin(
        train_years
    )

    test_mask = (
        df["Year"] == test_year
    )


    X_train = df.loc[
        train_mask,
        FEATURE_COLUMNS
    ].copy()

    y_train = df.loc[
        train_mask,
        TARGET_COLUMN
    ].astype(int)


    X_test = df.loc[
        test_mask,
        FEATURE_COLUMNS
    ].copy()

    y_test = df.loc[
        test_mask,
        TARGET_COLUMN
    ].astype(int)


    # ========================================================
    # PRINT DATA INFORMATION
    # ========================================================

    print("\nTraining rows:")

    print(
        len(X_train)
    )

    print("\nTest rows:")

    print(
        len(X_test)
    )


    print("\nTraining target:")

    print(
        y_train.value_counts()
        .sort_index()
    )


    print("\nTest target:")

    print(
        y_test.value_counts()
        .sort_index()
    )


    # ========================================================
    # VALIDATE TARGET
    # ========================================================

    if y_train.nunique() < 2:

        print(
            "\nSkipping split because training data "
            "contains only one target class."
        )

        return None


    if y_test.nunique() < 2:

        print(
            "\nWarning: test data contains only one "
            "target class."
        )


    # ========================================================
    # CREATE MODEL
    # ========================================================

    pipeline = create_model(
        y_train
    )


    # ========================================================
    # TRAIN
    # ========================================================

    print(
        "\nTraining model..."
    )

    pipeline.fit(
        X_train,
        y_train
    )


    # ========================================================
    # PREDICT
    # ========================================================

    print(
        "Generating predictions..."
    )

    y_pred = pipeline.predict(
        X_test
    )

    y_probability = pipeline.predict_proba(
        X_test
    )[:, 1]


    # ========================================================
    # METRICS
    # ========================================================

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


    # ROC-AUC requires both classes in test data.

    if y_test.nunique() == 2:

        roc_auc = roc_auc_score(
            y_test,
            y_probability
        )

        pr_auc = average_precision_score(
            y_test,
            y_probability
        )

    else:

        roc_auc = np.nan

        pr_auc = np.nan


    # ========================================================
    # PRINT RESULTS
    # ========================================================

    print("\nMetrics:")

    print(
        f"Accuracy:  {accuracy:.4f}"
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

    if not np.isnan(roc_auc):

        print(
            f"ROC-AUC:   {roc_auc:.4f}"
        )

        print(
            f"PR-AUC:    {pr_auc:.4f}"
        )

    else:

        print(
            "ROC-AUC:   N/A"
        )

        print(
            "PR-AUC:    N/A"
        )


    # ========================================================
    # CONFUSION MATRIX
    # ========================================================

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            y_pred
        )
    )


    # ========================================================
    # CLASSIFICATION REPORT
    # ========================================================

    print(
        "\nClassification Report:"
    )

    print(
        classification_report(
            y_test,
            y_pred,
            zero_division=0
        )
    )


    # ========================================================
    # PREDICTION DETAILS
    # ========================================================

    results = X_test[
        [
            "Crop",
            "State",
            "Year"
        ]
    ].copy()

    results["Actual"] = (
        y_test.values
    )

    results["Predicted"] = (
        y_pred
    )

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

    print(
        "\nPredictions:"
    )

    print(
        results.to_string(
            index=False
        )
    )


    # ========================================================
    # RETURN METRICS
    # ========================================================

    return {

        "train_years":
            ",".join(
                map(
                    str,
                    train_years
                )
            ),

        "test_year":
            test_year,

        "train_rows":
            len(X_train),

        "test_rows":
            len(X_test),

        "accuracy":
            accuracy,

        "precision":
            precision,

        "recall":
            recall,

        "f1":
            f1,

        "roc_auc":
            roc_auc,

        "pr_auc":
            pr_auc
    }


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("WALK-FORWARD VALIDATION")
    print("EARLY WARNING XGBOOST MODEL")
    print("=" * 70)


    # ========================================================
    # LOAD DATA
    # ========================================================

    df = load_dataset()


    # ========================================================
    # SHOW AVAILABLE YEARS
    # ========================================================

    print("\nAvailable years:")

    print(
        sorted(
            df["Year"]
            .unique()
        )
    )


    # ========================================================
    # WALK-FORWARD VALIDATION
    # ========================================================

    validation_results = []


    # --------------------------------------------------------
    # Experiment 1
    #
    # Train: 2021
    # Test:  2022
    # --------------------------------------------------------

    result = evaluate_split(
        df,
        train_years=[2021],
        test_year=2022
    )

    if result is not None:

        validation_results.append(
            result
        )


    # --------------------------------------------------------
    # Experiment 2
    #
    # Train: 2021 + 2022
    # Test:  2023
    # --------------------------------------------------------

    result = evaluate_split(
        df,
        train_years=[
            2021,
            2022
        ],
        test_year=2023
    )

    if result is not None:

        validation_results.append(
            result
        )


    # --------------------------------------------------------
    # Experiment 3
    #
    # Train: 2021 + 2022 + 2023
    # Test:  2024
    # --------------------------------------------------------

    result = evaluate_split(
        df,
        train_years=[
            2021,
            2022,
            2023
        ],
        test_year=2024
    )

    if result is not None:

        validation_results.append(
            result
        )


    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n")
    print("=" * 70)
    print("WALK-FORWARD VALIDATION SUMMARY")
    print("=" * 70)


    if not validation_results:

        print(
            "\nNo valid validation results."
        )

        return


    results_df = pd.DataFrame(
        validation_results
    )


    display_columns = [
        "train_years",
        "test_year",
        "train_rows",
        "test_rows",
        "accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
        "pr_auc"
    ]


    print(
        results_df[
            display_columns
        ].to_string(
            index=False
        )
    )


    # ========================================================
    # AVERAGE METRICS
    # ========================================================

    print("\n")
    print("=" * 70)
    print("AVERAGE WALK-FORWARD PERFORMANCE")
    print("=" * 70)


    metric_columns = [
        "accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
        "pr_auc"
    ]


    for metric in metric_columns:

        value = results_df[
            metric
        ].mean()

        print(
            f"{metric.upper():12s}: {value:.4f}"
        )


    # ========================================================
    # BEST / WORST YEAR
    # ========================================================

    print("\n")
    print("=" * 70)
    print("YEAR-BY-YEAR F1 PERFORMANCE")
    print("=" * 70)


    for _, row in results_df.iterrows():

        print(
            f"Test year {int(row['test_year'])}: "
            f"F1 = {row['f1']:.4f}"
        )


    # ========================================================
    # INTERPRETATION
    # ========================================================

    average_f1 = (
        results_df["f1"]
        .mean()
    )

    average_roc_auc = (
        results_df["roc_auc"]
        .mean()
    )


    print("\n")
    print("=" * 70)
    print("VALIDATION INTERPRETATION")
    print("=" * 70)


    if average_roc_auc >= 0.80:

        print(
            "ROC-AUC indicates strong overall "
            "ranking ability."
        )

    elif average_roc_auc >= 0.70:

        print(
            "ROC-AUC indicates reasonable "
            "ranking ability."
        )

    else:

        print(
            "ROC-AUC indicates that the model "
            "needs improvement."
        )


    if average_f1 >= 0.70:

        print(
            "Average F1 indicates good balance "
            "between precision and recall."
        )

    elif average_f1 >= 0.50:

        print(
            "Average F1 indicates moderate "
            "shortage detection performance."
        )

    else:

        print(
            "Average F1 indicates weak "
            "shortage detection performance."
        )


    print("\n")
    print("=" * 70)
    print("WALK-FORWARD VALIDATION COMPLETE")
    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()