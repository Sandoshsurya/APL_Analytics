"""
ML Enhancement Module
APL Logistics Supply Chain Analytics
======================================
Phase 1: Customer Segmentation (K-Means)
Phase 2: Profit Prediction (XGBoost)
Phase 3: Discount Optimisation (Regression)

Run standalone:  python ml/ml_models.py
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.linear_model import LinearRegression, Ridge
import warnings
warnings.filterwarnings("ignore")

import os
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "APL_Logistics.csv")


def load_clean():
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df.rename(columns={
        "Benefit per order":        "Profit",
        "Order Item Discount Rate": "Discount_Rate",
        "Order Item Product Price": "Item_Price",
        "Order Item Profit Ratio":  "Profit_Ratio",
        "Order Item Quantity":      "Quantity",
    }, inplace=True)
    num_cols = ["Sales","Profit","Discount_Rate","Product Price","Profit_Ratio","Quantity","Sales per customer"]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    df.dropna(subset=["Sales","Profit"], inplace=True)
    return df


# ─────────────────────────────────────────────────────────────
# PHASE 1 — Customer Segmentation with K-Means
# ─────────────────────────────────────────────────────────────
def phase1_customer_segmentation(df, n_clusters=4):
    """
    Cluster customers by RFM proxy metrics:
    - Total Sales (Monetary)
    - Order Count (Frequency)
    - Average Discount (Behavioral)
    """
    print("\n" + "="*55)
    print("PHASE 1 — Customer Segmentation (K-Means)")
    print("="*55)

    if "Customer Id" not in df.columns:
        print("Customer Id column missing. Skipping.")
        return df

    cust = (
        df.groupby("Customer Id")
          .agg(
              Total_Sales    = ("Sales",         "sum"),
              Order_Count    = ("Sales",         "count"),
              Avg_Discount   = ("Discount_Rate", "mean"),
              Total_Profit   = ("Profit",        "sum"),
          )
          .reset_index()
    )
    cust["Avg_Order_Value"] = cust["Total_Sales"] / cust["Order_Count"]

    features = ["Total_Sales","Order_Count","Avg_Discount","Avg_Order_Value"]
    scaler = StandardScaler()
    X = scaler.fit_transform(cust[features])

    # Elbow: use provided n_clusters (default 4)
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cust["Cluster"] = km.fit_predict(X)

    # Label clusters by Total_Sales rank
    cluster_stats = cust.groupby("Cluster")["Total_Sales"].mean().sort_values(ascending=False)
    label_map = {c: l for c, l in zip(cluster_stats.index, ["Platinum","Gold","Silver","Bronze"])}
    cust["Segment_Label"] = cust["Cluster"].map(label_map)

    print(cust.groupby("Segment_Label")[features].mean().round(2).to_string())
    print(f"\n✅ Segmented {len(cust):,} customers into {n_clusters} clusters")
    return cust


# ─────────────────────────────────────────────────────────────
# PHASE 2 — Profit Prediction (XGBoost / Ridge fallback)
# ─────────────────────────────────────────────────────────────
def phase2_profit_prediction(df):
    """
    Predict Profit per order using:
    Sales, Discount_Rate, Category, Market, Customer Segment,
    Shipping Mode, Product Price, Quantity
    """
    print("\n" + "="*55)
    print("PHASE 2 — Profit Prediction")
    print("="*55)

    FEATURES = ["Sales","Discount_Rate","Product Price","Quantity",
                "Category Name","Market","Customer Segment","Shipping Mode"]
    TARGET   = "Profit"

    cols_present = [c for c in FEATURES + [TARGET] if c in df.columns]
    data = df[cols_present].dropna()

    # Encode categoricals
    le_dict = {}
    cat_cols = ["Category Name","Market","Customer Segment","Shipping Mode"]
    for col in cat_cols:
        if col in data.columns:
            le = LabelEncoder()
            data[col] = le.fit_transform(data[col].astype(str))
            le_dict[col] = le

    X = data[[c for c in FEATURES if c in data.columns]]
    y = data[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    try:
        from xgboost import XGBRegressor
        model = XGBRegressor(n_estimators=200, max_depth=6, learning_rate=0.05,
                              subsample=0.8, random_state=42, n_jobs=-1)
        model_name = "XGBoost"
    except ImportError:
        model = Ridge(alpha=1.0)
        model_name = "Ridge Regression (XGBoost not installed)"

    model.fit(X_train, y_train)
    preds = model.predict(X_test)

    r2  = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)

    print(f"Model   : {model_name}")
    print(f"R² Score: {r2:.4f}")
    print(f"MAE     : ${mae:.2f} per order")
    print(f"✅ Model trained on {len(X_train):,} orders | tested on {len(X_test):,}")

    # Feature importance (XGBoost only)
    if model_name.startswith("XGBoost"):
        importance = pd.Series(model.feature_importances_, index=X.columns)
        print("\nTop Feature Importances:")
        print(importance.sort_values(ascending=False).head(6).to_string())

    return model, le_dict, r2, mae


# ─────────────────────────────────────────────────────────────
# PHASE 3 — Discount Optimisation
# ─────────────────────────────────────────────────────────────
def phase3_discount_optimisation(df):
    """
    Find the optimal discount rate per category that
    maximises average profit while maintaining positive orders.
    """
    print("\n" + "="*55)
    print("PHASE 3 — Discount Optimisation")
    print("="*55)

    results = []
    for cat in df["Category Name"].dropna().unique():
        cat_df = df[df["Category Name"] == cat].copy()
        if len(cat_df) < 30:
            continue

        # Try polynomial regression: Profit ~ Discount_Rate + Discount_Rate²
        X = cat_df["Discount_Rate"].values.reshape(-1,1)
        X_poly = np.hstack([X, X**2])
        y = cat_df["Profit"].values

        try:
            from sklearn.pipeline import Pipeline
            from sklearn.preprocessing import PolynomialFeatures
            poly = Pipeline([("poly", PolynomialFeatures(degree=2, include_bias=False)),
                             ("reg",  Ridge(alpha=1.0))])
            poly.fit(X, y)

            # Grid search for optimal discount
            grid = np.linspace(0, 0.25, 500)
            preds = poly.predict(grid.reshape(-1,1))
            opt_disc = grid[np.argmax(preds)]
            opt_profit = preds.max()
        except Exception:
            opt_disc   = cat_df.groupby(pd.cut(cat_df["Discount_Rate"], bins=5))["Profit"].mean().idxmax().mid
            opt_profit = cat_df["Profit"].max()

        results.append({
            "Category":       cat,
            "Optimal_Discount": round(opt_disc * 100, 1),
            "Predicted_Profit": round(opt_profit, 2),
            "Current_Avg_Disc": round(cat_df["Discount_Rate"].mean() * 100, 1),
        })

    opt_df = pd.DataFrame(results).sort_values("Predicted_Profit", ascending=False)
    print(opt_df.head(10).to_string(index=False))
    print(f"\n✅ Optimal discount found for {len(opt_df)} categories")
    return opt_df


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Loading data...")
    df = load_clean()
    print(f"Dataset: {len(df):,} rows × {len(df.columns)} columns")

    # Run all phases
    cust_segments = phase1_customer_segmentation(df)
    model, encoders, r2, mae = phase2_profit_prediction(df)
    opt_discounts = phase3_discount_optimisation(df)

    print("\n" + "="*55)
    print("ALL ML PHASES COMPLETE ✅")
    print("="*55)
