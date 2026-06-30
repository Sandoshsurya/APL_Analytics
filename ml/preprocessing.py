"""
ML Preprocessing Utilities
APL Logistics Analytics
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler


def prepare_customer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-customer features for clustering."""
    agg = df.groupby("Customer Id").agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Avg_Discount=("Discount_Rate", "mean"),
        Order_Count=("Sales", "count"),
    ).reset_index()
    agg.dropna(inplace=True)
    return agg


def prepare_profit_features(df: pd.DataFrame):
    """Return X, y for profit prediction."""
    cols = ["Sales", "Discount_Rate", "Quantity", "Product Price"]
    available = [c for c in cols if c in df.columns]
    sub = df[available + ["Profit"]].dropna()
    X = sub[available]
    y = sub["Profit"]
    return X, y, available


def prepare_delivery_features(df: pd.DataFrame):
    """Return X, y for late delivery classification."""
    cat_cols = ["Shipping Mode", "Market", "Order Region"]
    num_cols = ["Quantity", "Discount_Rate"]

    available_cat = [c for c in cat_cols if c in df.columns]
    available_num = [c for c in num_cols if c in df.columns]
    all_cols = available_cat + available_num

    sub = df[all_cols + ["Late_Risk"]].dropna()

    encoders = {}
    for col in available_cat:
        le = LabelEncoder()
        sub = sub.copy()
        sub[col] = le.fit_transform(sub[col].astype(str))
        encoders[col] = le

    X = sub[all_cols]
    y = sub["Late_Risk"]
    return X, y, all_cols, encoders
