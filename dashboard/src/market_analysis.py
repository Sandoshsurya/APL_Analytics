"""
Market Analysis Module
APL Logistics Supply Chain Analytics
======================================
Functions for geographic revenue breakdown, country-level ranking,
regional profit analysis, and market × segment heatmaps.
"""

import pandas as pd
import numpy as np


def get_market_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue, Profit, and Margin by Market."""
    mkt = (
        df.groupby("Market")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
          .reset_index()
    )
    mkt["Margin"] = mkt["Profit"] / mkt["Revenue"] * 100
    return mkt.sort_values("Revenue", ascending=False)


def get_country_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue, Profit, and Margin by Order Country."""
    if "Order Country" not in df.columns:
        return pd.DataFrame()
    ctry = (
        df.groupby("Order Country")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
          .reset_index()
    )
    ctry["Margin"] = ctry["Profit"] / ctry["Revenue"] * 100
    return ctry.sort_values("Revenue", ascending=False)


def get_region_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue and Profit by Order Region."""
    if "Order Region" not in df.columns:
        return pd.DataFrame()
    reg = (
        df.groupby("Order Region")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
          .reset_index()
    )
    reg["Margin"] = reg["Profit"] / reg["Revenue"] * 100
    return reg.sort_values("Profit", ascending=False)


def get_market_segment_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Pivot: Market × Customer Segment → Revenue ($M)."""
    return df.pivot_table(
        index="Market",
        columns="Customer Segment",
        values="Sales",
        aggfunc="sum",
    ).fillna(0)


def get_market_kpis(df: pd.DataFrame) -> dict:
    """Return market-level KPI dict."""
    n_markets   = df["Market"].nunique() if "Market" in df.columns else 0
    n_countries = df["Order Country"].nunique() if "Order Country" in df.columns else 0
    n_regions   = df["Order Region"].nunique()  if "Order Region"  in df.columns else 0
    total_rev   = df["Sales"].sum()
    return {
        "n_markets":    n_markets,
        "n_countries":  n_countries,
        "n_regions":    n_regions,
        "total_revenue":total_rev,
    }
