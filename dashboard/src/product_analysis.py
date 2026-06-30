"""
Product Analysis Module
APL Logistics Supply Chain Analytics
======================================
Functions for category profitability, top product rankings,
price-vs-margin scatter prep, and cross-segment heatmaps.
"""

import pandas as pd
import numpy as np


def get_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue, Profit and Margin per Category Name."""
    cat = (
        df.groupby("Category Name")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
          .reset_index()
    )
    cat["Margin"] = cat["Profit"] / cat["Revenue"] * 100
    return cat.sort_values("Revenue", ascending=False)


def get_top_products(df: pd.DataFrame, n: int = 10, by: str = "Profit") -> pd.DataFrame:
    """Return top N products by the chosen metric (Profit or Revenue)."""
    if "Product Name" not in df.columns:
        return pd.DataFrame()
    prod = (
        df.groupby("Product Name")
          .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"))
          .reset_index()
          .sort_values(by, ascending=False)
          .head(n)
    )
    prod["Margin"] = prod["Profit"] / prod["Revenue"] * 100
    return prod


def get_price_margin_scatter(df: pd.DataFrame) -> pd.DataFrame:
    """Build scatter-ready DataFrame: avg Price, avg Margin, total Revenue per product."""
    if "Product Name" not in df.columns:
        return pd.DataFrame()
    scatter = (
        df.groupby("Product Name")
          .agg(
              Price  =("Product Price",      "mean"),
              Margin =("Profit_Margin_Pct",  "mean"),
              Revenue=("Sales",              "sum"),
              Profit =("Profit",             "sum"),
          )
          .reset_index()
          .dropna(subset=["Price", "Margin"])
    )
    # Remove extreme margin outliers
    scatter = scatter[(scatter["Margin"] > -200) & (scatter["Margin"] < 200)]
    return scatter


def get_category_segment_heatmap(df: pd.DataFrame, max_cats: int = 12) -> pd.DataFrame:
    """Pivot: Category Name × Customer Segment → Profit ($)."""
    return df.pivot_table(
        index="Category Name",
        columns="Customer Segment",
        values="Profit",
        aggfunc="sum",
    ).fillna(0).head(max_cats)


def get_product_kpis(df: pd.DataFrame) -> dict:
    """Return product-level KPI dict."""
    n_products = df["Product Name"].nunique() if "Product Name" in df.columns else 0
    n_cats     = df["Category Name"].nunique() if "Category Name" in df.columns else 0
    total_rev  = df["Sales"].sum()
    margin_pct = (df["Profit"].sum() / total_rev * 100) if total_rev else 0
    return {
        "n_products":   n_products,
        "n_categories": n_cats,
        "total_revenue":total_rev,
        "profit_margin":margin_pct,
    }
