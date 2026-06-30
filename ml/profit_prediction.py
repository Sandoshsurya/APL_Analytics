"""
Profit Prediction — ML Phase 2
APL Logistics Supply Chain Analytics
======================================
XGBoost (or Ridge fallback) regression model to predict
per-order profit before the order is placed.

Usage:
    python ml/profit_prediction.py
    python ml/profit_prediction.py --save          # saves model to ml/models/
"""

import argparse
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.linear_model import Ridge

DATA_PATH  = os.path.join(os.path.dirname(__file__), "../data/APL_Logistics.csv")
MODEL_DIR  = os.path.join(os.path.dirname(__file__), "models")

FEATURES = [
    "Sales", "Discount_Rate", "Product Price", "Quantity",
    "Category Name", "Market", "Customer Segment", "Shipping Mode",
]
TARGET = "Profit"
CAT_COLS = ["Category Name", "Market", "Customer Segment", "Shipping Mode"]


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df.rename(columns={
        "Benefit per order":        "Profit",
        "Order Item Discount Rate": "Discount_Rate",
        "Order Item Product Price": "Item_Price",
        "Order Item Profit Ratio":  "Profit_Ratio",
        "Order Item Quantity":      "Quantity",
    }, inplace=True)
    num_cols = ["Sales", "Profit", "Discount_Rate", "Product Price", "Quantity"]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.dropna(subset=["Sales", "Profit"])


def build_features(df: pd.DataFrame):
    cols_avail = [c for c in FEATURES + [TARGET] if c in df.columns]
    data = df[cols_avail].dropna().copy()
    le_dict = {}
    for col in CAT_COLS:
        if col in data.columns:
            le = LabelEncoder()
            data[col] = le.fit_transform(data[col].astype(str))
            le_dict[col] = le
    X = data[[c for c in FEATURES if c in data.columns]]
    y = data[TARGET]
    return X, y, le_dict


def train(X, y):
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    try:
        from xgboost import XGBRegressor
        model = XGBRegressor(
            n_estimators=300, max_depth=6, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1,
        )
        model_name = "XGBoost"
    except ImportError:
        print("XGBoost not installed — falling back to Ridge Regression.")
        model = Ridge(alpha=1.0)
        model_name = "Ridge"

    model.fit(X_train, y_train)
    preds = model.predict(X_test)

    r2  = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    rmse = mean_squared_error(y_test, preds) ** 0.5

    print(f"\n{'='*55}")
    print(f"Model     : {model_name}")
    print(f"R² Score  : {r2:.4f}")
    print(f"MAE       : ${mae:.2f} per order")
    print(f"RMSE      : ${rmse:.2f}")
    print(f"Train rows: {len(X_train):,}  |  Test rows: {len(X_test):,}")
    print(f"{'='*55}")

    if model_name == "XGBoost":
        imp = pd.Series(model.feature_importances_, index=X.columns)
        print("\nTop Feature Importances:")
        print(imp.sort_values(ascending=False).head(6).to_string())

    return model, r2, mae


def save_model(model, le_dict, r2, mae):
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(MODEL_DIR, "profit_model.pkl")
    with open(path, "wb") as f:
        pickle.dump({"model": model, "le_dict": le_dict, "r2": r2, "mae": mae}, f)
    print(f"\nModel saved → {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", action="store_true", help="Save model to models/")
    args = parser.parse_args()

    print("Loading data...")
    df = load_clean()
    print(f"Dataset: {len(df):,} rows")

    X, y, le_dict = build_features(df)
    model, r2, mae = train(X, y)

    if args.save:
        save_model(model, le_dict, r2, mae)
