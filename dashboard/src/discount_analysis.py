"""
Discount Analysis Module
APL Logistics Supply Chain Analytics
======================================
Functions for discount bucket profitability, scatter prep,
category × discount heatmaps, and optimal-zone calculation.
"""

import pandas as pd
import numpy as np


def get_discount_bucket_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Average and total profit per Discount_Bucket."""
    if "Discount_Bucket" not in df.columns:
        return pd.DataFrame()
    bucket = (
        df.groupby("Discount_Bucket", observed=True)
          .agg(
              Avg_Profit  =("Profit", "mean"),
              Total_Orders=("Profit", "count"),
              Total_Profit=("Profit", "sum"),
          )
          .reset_index()
    )
    return bucket


def get_discount_scatter_sample(df: pd.DataFrame, n: int = 5000) -> pd.DataFrame:
    """Return a random sample for the discount-rate vs profit scatter."""
    return df.sample(min(n, len(df)), random_state=42)[
        ["Discount_Rate", "Profit", "Customer Segment"]
    ].dropna()


def get_category_discount_heatmap(df: pd.DataFrame, max_cats: int = 12) -> pd.DataFrame:
    """Pivot: Category Name × Discount_Bucket → mean Profit per order."""
    if "Discount_Bucket" not in df.columns:
        return pd.DataFrame()
    raw = (
        df.groupby(["Category Name", "Discount_Bucket"], observed=True)["Profit"]
          .mean()
          .reset_index()
    )
    return raw.pivot(index="Category Name", columns="Discount_Bucket", values="Profit").fillna(0).head(max_cats)


def get_optimal_discount_zone(df: pd.DataFrame, bins: int = 20) -> pd.DataFrame:
    """
    Compute average profit across evenly-spaced discount rate bins.
    Returns a DataFrame with disc_mid (%) and Profit columns.
    """
    disc_line = (
        df.groupby(pd.cut(df["Discount_Rate"], bins=bins))["Profit"]
          .mean()
          .reset_index()
    )
    disc_line["disc_mid"] = disc_line["Discount_Rate"].apply(
        lambda x: x.mid * 100 if hasattr(x, "mid") else 0
    )
    return disc_line.dropna(subset=["Profit"])


def get_discount_kpis(df: pd.DataFrame) -> dict:
    """Return discount-level KPI dict."""
    avg_disc = df["Discount_Rate"].mean() * 100 if "Discount_Rate" in df.columns else 0
    total_discount_cost = (
        df["Discount_Amount"].sum() if "Discount_Amount" in df.columns
        else (df["Sales"] * df["Discount_Rate"]).sum()
    )
    zero_disc_profit = df[df["Discount_Rate"] == 0]["Profit"].mean() if "Discount_Rate" in df.columns else 0
    high_disc_profit = df[df["Discount_Rate"] >= 0.20]["Profit"].mean() if "Discount_Rate" in df.columns else 0
    disc_drag = zero_disc_profit - (high_disc_profit if not np.isnan(high_disc_profit) else 0)
    return {
        "avg_discount":        avg_disc,
        "total_discount_cost": total_discount_cost,
        "zero_disc_profit":    zero_disc_profit,
        "disc_drag":           disc_drag,
    }
