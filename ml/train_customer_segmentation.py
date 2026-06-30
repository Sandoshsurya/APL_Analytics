"""
Train Customer Segmentation – KMeans
Run once: python ml/train_customer_segmentation.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from dashboard.src.data_loader import load_data_raw
from ml.preprocessing import prepare_customer_features

SAVE_PATH = os.path.join(os.path.dirname(__file__), "saved_models", "customer_clusters.pkl")


def train():
    df = load_data_raw()
    cust_df = prepare_customer_features(df)

    features = ["Total_Sales", "Total_Profit", "Avg_Discount"]
    X = cust_df[features].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    kmeans.fit(X_scaled)

    artifact = {
        "model": kmeans,
        "scaler": scaler,
        "features": features,
    }

    joblib.dump(artifact, SAVE_PATH)
    print(f"✅ Customer segmentation model saved → {SAVE_PATH}")


if __name__ == "__main__":
    train()
