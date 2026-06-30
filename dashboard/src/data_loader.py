"""
Data Loader Module
APL Logistics Supply Chain Analytics
Loads, cleans, and caches the main dataset.
"""

import pandas as pd
import numpy as np
import streamlit as st
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../data/APL_Logistics.csv")


@st.cache_data(show_spinner="Loading dataset...")
def load_data() -> pd.DataFrame:
    """Load and clean the APL Logistics dataset."""
    df = pd.read_csv(DATA_PATH, encoding="latin1")

    # --- Rename for convenience ---
    df.rename(columns={
        "Benefit per order":        "Profit",
        "Order Item Discount Rate": "Discount_Rate",
        "Order Item Discount":      "Discount_Amount",
        "Order Profit Per Order":   "Order_Profit",
        "Order Item Product Price": "Item_Price",
        "Order Item Profit Ratio":  "Profit_Ratio",
        "Order Item Quantity":      "Quantity",
        "Order Item Total":         "Item_Total",
        "Days for shipping (real)": "Actual_Ship_Days",
        "Days for shipment (scheduled)": "Scheduled_Ship_Days",
        "Late_delivery_risk":       "Late_Risk",
    }, inplace=True)

    # --- Clean numeric columns ---
    num_cols = ["Sales", "Profit", "Discount_Rate", "Discount_Amount",
                "Product Price", "Profit_Ratio", "Quantity", "Item_Total",
                "Sales per customer", "Order_Profit"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df.dropna(subset=["Sales", "Profit"], inplace=True)

    # --- Derived KPIs ---
    df["Profit_Margin_Pct"] = (df["Profit"] / df["Sales"].replace(0, np.nan)) * 100
    df["Is_Profitable"] = df["Profit"] > 0
    df["Discount_Bucket"] = pd.cut(
        df["Discount_Rate"],
        bins=[-0.001, 0.0, 0.05, 0.10, 0.15, 0.20, 0.25],
        labels=["0%", "1–5%", "6–10%", "11–15%", "16–20%", "21–25%"]
    )

    # Customer Value Segment using qcut on Sales per customer
    if "Sales per customer" in df.columns:
        df["Customer_Tier"] = pd.qcut(
            df["Sales per customer"],
            q=4,
            labels=["Bronze", "Silver", "Gold", "Platinum"],
            duplicates="drop"
        )

    return df


def load_data_raw() -> pd.DataFrame:
    """Non-cached version for ML training scripts."""
    return load_data()


def get_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level KPI values."""
    total_revenue   = df["Sales"].sum()
    total_profit    = df["Profit"].sum()
    profit_margin   = (total_profit / total_revenue * 100) if total_revenue else 0
    unique_customers = df["Customer Id"].nunique() if "Customer Id" in df.columns else 0
    avg_discount    = df["Discount_Rate"].mean() * 100
    profitable_pct  = df["Is_Profitable"].mean() * 100

    return {
        "total_revenue":     total_revenue,
        "total_profit":      total_profit,
        "profit_margin":     profit_margin,
        "unique_customers":  unique_customers,
        "avg_discount":      avg_discount,
        "profitable_orders": profitable_pct,
    }
