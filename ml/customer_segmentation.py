"""
Customer Segmentation — ML Phase 1
APL Logistics Supply Chain Analytics
======================================
K-Means clustering on RFM-proxy features to create
data-driven customer segments (replacing manual qcut tiers).

Usage:
    python ml/customer_segmentation.py
    python ml/customer_segmentation.py --save --n_clusters 4
"""

import argparse
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/APL_Logistics.csv")
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

CLUSTER_LABELS = ["Platinum", "Gold", "Silver", "Bronze"]


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df.rename(columns={
        "Benefit per order":        "Profit",
        "Order Item Discount Rate": "Discount_Rate",
    }, inplace=True)
    for col in ["Sales", "Profit", "Discount_Rate", "Sales per customer"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["Sales", "Profit"])


def build_customer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per customer: Monetary, Frequency, Discount (Behavioral), AOV."""
    if "Customer Id" not in df.columns:
        raise ValueError("Customer Id column not found in dataset.")
    cust = (
        df.groupby("Customer Id")
          .agg(
              Total_Sales  =("Sales",         "sum"),
              Order_Count  =("Sales",         "count"),
              Avg_Discount =("Discount_Rate", "mean"),
              Total_Profit =("Profit",        "sum"),
          )
          .reset_index()
    )
    cust["Avg_Order_Value"] = cust["Total_Sales"] / cust["Order_Count"]
    return cust


def run_elbow(X_scaled: np.ndarray, max_k: int = 8) -> list:
    inertias = []
    for k in range(2, max_k + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        inertias.append(km.inertia_)
    return inertias


def segment(df_cust: pd.DataFrame, n_clusters: int = 4):
    features = ["Total_Sales", "Order_Count", "Avg_Discount", "Avg_Order_Value"]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_cust[features])

    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df_cust = df_cust.copy()
    df_cust["Cluster"] = km.fit_predict(X_scaled)

    sil = silhouette_score(X_scaled, df_cust["Cluster"])
    print(f"\nSilhouette Score : {sil:.4f}  (higher is better, range −1 to 1)")

    # Rank clusters by average Total_Sales; assign labels accordingly
    rank = (
        df_cust.groupby("Cluster")["Total_Sales"]
               .mean()
               .sort_values(ascending=False)
               .index
    )
    label_map = {c: l for c, l in zip(rank, CLUSTER_LABELS[:n_clusters])}
    df_cust["Segment_Label"] = df_cust["Cluster"].map(label_map)

    print("\nCluster Profile (mean values):")
    print(df_cust.groupby("Segment_Label")[features].mean().round(2).to_string())
    print(f"\n✅ Segmented {len(df_cust):,} customers into {n_clusters} clusters")

    return df_cust, km, scaler, label_map


def save_model(km, scaler, label_map, silhouette):
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(MODEL_DIR, "segmentation_model.pkl")
    with open(path, "wb") as f:
        pickle.dump({
            "model":       km,
            "scaler":      scaler,
            "label_map":   label_map,
            "silhouette":  silhouette,
        }, f)
    print(f"\nModel saved → {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n_clusters", type=int, default=4)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()

    print("Loading data...")
    df = load_clean()
    print(f"Dataset: {len(df):,} rows")

    df_cust = build_customer_features(df)
    print(f"Customer records: {len(df_cust):,}")

    df_seg, km, scaler, label_map = segment(df_cust, n_clusters=args.n_clusters)

    features = ["Total_Sales", "Order_Count", "Avg_Discount", "Avg_Order_Value"]
    X_scaled = scaler.transform(df_cust[features])
    sil = silhouette_score(X_scaled, df_seg["Cluster"])

    # Export labelled customer table
    out_path = os.path.join(os.path.dirname(__file__), "../outputs/predictions/customer_segments.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df_seg.to_csv(out_path, index=False)
    print(f"\nSegmented customers saved → {out_path}")

    if args.save:
        save_model(km, scaler, label_map, sil)
