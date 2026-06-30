"""
Customer Analysis Module
APL Logistics Supply Chain Analytics
=====================================
Functions for customer segmentation, value tier analysis,
top customer rankings, and retention insights.
"""

import pandas as pd
import numpy as np


def get_segment_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue, Profit, Orders and Margin grouped by Customer Segment."""
    seg = (
        df.groupby("Customer Segment")
          .agg(
              Revenue=("Sales",   "sum"),
              Profit =("Profit",  "sum"),
              Orders =("Sales",   "count"),
          )
          .reset_index()
    )
    seg["Margin"] = seg["Profit"] / seg["Revenue"] * 100
    seg["Avg_Order_Value"] = seg["Revenue"] / seg["Orders"]
    return seg.sort_values("Revenue", ascending=False)


def get_customer_tier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate metrics per Customer_Tier (Platinum/Gold/Silver/Bronze)."""
    if "Customer_Tier" not in df.columns:
        return pd.DataFrame()
    tier = (
        df.groupby("Customer_Tier")
          .agg(
              Customers=("Customer Id", "nunique"),
              Revenue  =("Sales",       "sum"),
              Profit   =("Profit",      "sum"),
          )
          .reset_index()
    )
    tier["Avg_Revenue"] = tier["Revenue"] / tier["Customers"]
    tier["Margin"]      = tier["Profit"]  / tier["Revenue"] * 100
    return tier


def get_top_customers(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Return the top N customers by Revenue with Profit and Margin."""
    if "Customer Id" not in df.columns:
        return pd.DataFrame()
    cust = (
        df.groupby("Customer Id")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Sales", "count"))
          .reset_index()
          .sort_values("Revenue", ascending=False)
          .head(n)
    )
    cust["Margin"] = cust["Profit"] / cust["Revenue"] * 100
    return cust


def get_segment_shipping_pivot(df: pd.DataFrame) -> pd.DataFrame:
    """Pivot table: Customer Segment × Shipping Mode → Profit ($K)."""
    return df.pivot_table(
        index="Customer Segment",
        columns="Shipping Mode",
        values="Profit",
        aggfunc="sum",
    ).fillna(0)


def get_customer_kpis(df: pd.DataFrame) -> dict:
    """Return customer-level KPI dict."""
    unique_customers = df["Customer Id"].nunique() if "Customer Id" in df.columns else 0
    total_revenue    = df["Sales"].sum()
    avg_rev_per_cust = total_revenue / max(unique_customers, 1)
    profitable_pct   = df["Is_Profitable"].mean() * 100 if "Is_Profitable" in df.columns else 0

    return {
        "unique_customers":   unique_customers,
        "total_revenue":      total_revenue,
        "avg_rev_per_cust":   avg_rev_per_cust,
        "profitable_orders":  profitable_pct,
    }
