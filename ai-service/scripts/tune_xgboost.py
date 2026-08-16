import pandas as pd
import os
import joblib
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from xgboost import XGBClassifier

def main():
    data_path = "datasets/early_warning_training_fixed.csv"
    model_dir = "models"
    os.makedirs(model_dir, exist_ok=True)
    
    if not os.path.exists(data_path):
        print(f"❌ Error: Could not find {data_path}")
        return

    print(f"Loading fixed dataset from {data_path}...")
    df = pd.read_csv(data_path)
    
    target_col = 'Shortage_Target'
    
    # Drop Year from features so the model generalizes to future years
    X = df.drop(columns=[target_col, 'Year'])
    y = df[target_col]
    
    print("\nFeatures used for training:")
    for col in X.columns:
        print(f" - {col}")
    
    # 1. Identify categorical vs numerical columns
    cat_cols = ['State', 'Crop']
    num_cols = [col for col in X.columns if col not in cat_cols]
    
    # 2. Build preprocessing pipelines
    num_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    cat_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='constant', fill_value='Unknown')),
        ('onehot', OneHotEncoder(handle_unknown='ignore'))
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', num_transformer, num_cols),
            ('cat', cat_transformer, cat_cols)
        ])
        
    # 3. Handle class imbalance dynamically
    pos_weight = (len(y) - sum(y)) / sum(y) if sum(y) > 0 else 1
    
    # 4. Define the classifier
    xgb = XGBClassifier(
        use_label_encoder=False, 
        eval_metric='logloss',
        scale_pos_weight=pos_weight,
        random_state=42
    )
    
    # 5. Assemble the final pipeline
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', xgb)
    ])
    
    # 6. Define the hyperparameter grid
    param_grid = {
        'classifier__n_estimators': [50, 100, 150, 200],
        'classifier__max_depth': [3, 4, 5, 6],
        'classifier__learning_rate': [0.01, 0.05, 0.1, 0.2],
        'classifier__subsample': [0.7, 0.8, 0.9, 1.0],
        'classifier__colsample_bytree': [0.7, 0.8, 0.9, 1.0]
    }
    
    print("\nStarting Hyperparameter Tuning with Cross-Validation...")
    print("(This will test 30 different parameter combinations)")
    
    # Using RandomizedSearchCV to find the best model efficiently
    search = RandomizedSearchCV(
        pipeline, 
        param_distributions=param_grid, 
        n_iter=30, 
        scoring='f1', # Optimizing for F1 since it's an imbalanced shortage warning system
        cv=3, 
        random_state=42,
        n_jobs=-1,
        verbose=1
    )
    
    search.fit(X, y)
    
    print("\n" + "=" * 70)
    print("✅ TUNING & TRAINING COMPLETE")
    print("=" * 70)
    print(f"Best Validation F1 Score: {search.best_score_:.4f}")
    print("\nBest Parameters Discovered:")
    for k, v in search.best_params_.items():
        print(f" - {k.replace('classifier__', '')}: {v}")
        
    # 7. Save the final optimized pipeline
    final_model_path = os.path.join(model_dir, 'early_warning_xgboost.pkl')
    joblib.dump(search.best_estimator_, final_model_path)
    print(f"\n✅ Final production-ready model saved to: {final_model_path}")

if __name__ == "__main__":
    main()