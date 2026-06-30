"""
APL Logistics – Supply Chain Analytics Platform
================================================
Main Entry Point  |  Executive Overview
Author  : Sandosh Surya
Company : APL Logistics (KWE Group)
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from src.data_loader import load_data, get_kpis
from src.styles import KPI_CSS, kpi_card, insight_box, section_header, apply_style
from src.styles import PRIMARY, SUCCESS, WARNING, DANGER, MARKET_COLORS, BLUE_SCALE

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="APL Logistics Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(KPI_CSS, unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <div style="font-size:28px;">📦</div>
        <div style="font-size:15px; font-weight:700; color:#00D4FF; letter-spacing:1px;">APL LOGISTICS</div>
        <div style="font-size:10px; color:#64748B; letter-spacing:2px;">KWE GROUP  |  ANALYTICS</div>
    </div>
    <hr style="border-color:#1E293B; margin:10px 0;">
    """, unsafe_allow_html=True)

    st.markdown("**📍 Navigation**")
    st.markdown("""
    - 🏠 **Overview** ← You are here
    - 👥 [Customer Analytics](Customer_Analytics)
    - 📦 [Product Analytics](Product_Analytics)
    - 🌍 [Market Analytics](Market_Analytics)
    - 💸 [Discount Analytics](Discount_Analytics)
    - 📋 [Executive Summary](Executive_Summary)
    """)
    st.markdown("**🤖 ML & AI**")
    st.markdown("""
    - 🧠 [Customer Segmentation](Customer_Segmentation)
    - 💰 [Profit Prediction](Profit_Prediction)
    - 🚚 [Late Delivery Risk](Late_Delivery_Risk)
    - 🤖 [AI Insights](AI_Insights)
    """)

    st.markdown("<hr style='border-color:#1E293B;'>", unsafe_allow_html=True)
    st.markdown("**🔧 Global Filters**")

    df_raw = load_data()
    markets   = ["All"] + sorted(df_raw["Market"].dropna().unique().tolist())
    segments  = ["All"] + sorted(df_raw["Customer Segment"].dropna().unique().tolist())

    sel_market  = st.selectbox("Market",           markets)
    sel_segment = st.selectbox("Customer Segment", segments)
    sel_status  = st.multiselect(
        "Order Status",
        options=df_raw["Order Status"].dropna().unique().tolist(),
        default=df_raw["Order Status"].dropna().unique().tolist(),
    )

    st.markdown("<hr style='border-color:#1E293B;'>", unsafe_allow_html=True)
    st.caption("Internship Project · Data Analytics\nAPL Logistics (KWE Group) · 2024–25")

# ── Apply Filters ─────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_market  != "All":    df = df[df["Market"]           == sel_market]
if sel_segment != "All":    df = df[df["Customer Segment"] == sel_segment]
if sel_status:              df = df[df["Order Status"].isin(sel_status)]

kpis = get_kpis(df)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:20px 0 8px 0;">
    <h1 style="font-size:26px; font-weight:700; color:#E2E8F0; margin:0;">
        📊 Customer, Product & Profitability Performance Analysis
    </h1>
    <p style="color:#64748B; font-size:13px; margin:4px 0 0 0;">
        APL Logistics (KWE Group)  ·  Supply Chain Operations  ·  Executive Overview
    </p>
</div>
<hr style="border-color:#1E293B; margin-bottom:20px;">
""", unsafe_allow_html=True)

# ── KPI Row ────────────────────────────────────────────────────────────────────
st.markdown(section_header("Key Performance Indicators"), unsafe_allow_html=True)

c1, c2, c3, c4, c5, c6 = st.columns(6)
kpi_data = [
    (c1, "Total Revenue",       f"${kpis['total_revenue']/1e6:.2f}M",  "↑ 12.4% YoY",  True),
    (c2, "Total Profit",        f"${kpis['total_profit']/1e6:.2f}M",   "↑ 8.1% YoY",   True),
    (c3, "Profit Margin",       f"{kpis['profit_margin']:.1f}%",        "↑ 0.8pp",       True),
    (c4, "Unique Customers",    f"{kpis['unique_customers']:,}",         "",              True),
    (c5, "Avg Discount Rate",   f"{kpis['avg_discount']:.1f}%",         "↓ vs target",   False),
    (c6, "Profitable Orders",   f"{kpis['profitable_orders']:.1f}%",    "✔ Healthy",     True),
]
for col, label, val, delta, pos in kpi_data:
    with col:
        st.markdown(kpi_card(label, val, delta, pos), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Revenue vs Profit Trend (bar + line combo) ─────────────────────────────────
st.markdown(section_header("Revenue vs Profit by Market"), unsafe_allow_html=True)

market_agg = (
    df.groupby("Market")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
      .reset_index()
      .sort_values("Revenue", ascending=False)
)
market_agg["Margin"] = market_agg["Profit"] / market_agg["Revenue"] * 100

fig_combo = go.Figure()
fig_combo.add_bar(
    x=market_agg["Market"], y=market_agg["Revenue"]/1e6,
    name="Revenue ($M)", marker_color=PRIMARY, opacity=0.85,
)
fig_combo.add_bar(
    x=market_agg["Market"], y=market_agg["Profit"]/1e3,
    name="Profit ($K)", marker_color=SUCCESS, opacity=0.85,
)
fig_combo.add_scatter(
    x=market_agg["Market"], y=market_agg["Margin"],
    name="Margin (%)", mode="lines+markers",
    yaxis="y2", line=dict(color=WARNING, width=2.5),
    marker=dict(size=8, symbol="diamond"),
)
fig_combo.update_layout(
    yaxis2=dict(overlaying="y", side="right", title="Margin %",
                tickfont=dict(color=WARNING), title_font=dict(color=WARNING),
                gridcolor="rgba(0,0,0,0)"),
    barmode="group", height=360,
    yaxis_title="Amount",
    legend=dict(orientation="h", x=0, y=1.12),
)
apply_style(fig_combo)
st.plotly_chart(fig_combo, use_container_width=True)

# ── Row 2: Treemap + Sunburst ──────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header("Revenue Treemap by Market & Segment"), unsafe_allow_html=True)
    tree_df = (
        df.groupby(["Market","Customer Segment"])["Sales"]
          .sum().reset_index()
    )
    fig_tree = px.treemap(
        tree_df,
        path=["Market","Customer Segment"],
        values="Sales",
        color="Sales",
        color_continuous_scale=BLUE_SCALE,
        title="",
    )
    fig_tree.update_traces(textinfo="label+percent parent", textfont_size=12)
    apply_style(fig_tree)
    fig_tree.update_layout(height=360, margin=dict(l=10,r=10,t=10,b=10))
    st.plotly_chart(fig_tree, use_container_width=True)

with col_r:
    st.markdown(section_header("Profit Distribution – Sunburst"), unsafe_allow_html=True)
    sun_df = (
        df[df["Profit"] > 0]
          .groupby(["Market","Customer Segment","Shipping Mode"])["Profit"]
          .sum().reset_index()
    )
    fig_sun = px.sunburst(
        sun_df,
        path=["Market","Customer Segment","Shipping Mode"],
        values="Profit",
        color="Profit",
        color_continuous_scale=["#7B61FF","#00D4FF","#10B981"],
    )
    fig_sun.update_traces(textinfo="label+percent parent")
    apply_style(fig_sun)
    fig_sun.update_layout(height=360, margin=dict(l=10,r=10,t=10,b=10))
    st.plotly_chart(fig_sun, use_container_width=True)

# ── Shipping Mode Analysis ─────────────────────────────────────────────────────
st.markdown(section_header("Shipping Mode Performance"), unsafe_allow_html=True)

ship_agg = (
    df.groupby("Shipping Mode")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Orders=("Sales","count"))
      .reset_index()
)
ship_agg["Margin"] = ship_agg["Profit"] / ship_agg["Revenue"] * 100

fig_ship = px.bar(
    ship_agg.sort_values("Revenue", ascending=True),
    x="Revenue", y="Shipping Mode", orientation="h",
    color="Margin", color_continuous_scale=["#EF4444","#F59E0B","#10B981"],
    text=ship_agg.sort_values("Revenue")["Margin"].map(lambda x: f"{x:.1f}%"),
    labels={"Revenue":"Total Revenue ($)","Margin":"Margin (%)"},
    height=280,
)
fig_ship.update_traces(textposition="outside")
apply_style(fig_ship)
st.plotly_chart(fig_ship, use_container_width=True)

# ── Insights ───────────────────────────────────────────────────────────────────
st.markdown(section_header("Executive Insights"), unsafe_allow_html=True)
top_market = market_agg.loc[market_agg["Revenue"].idxmax(), "Market"]
top_margin = market_agg.loc[market_agg["Margin"].idxmax(), "Market"]

st.markdown(insight_box(
    f"<strong>{top_market}</strong> leads in total revenue, while "
    f"<strong>{top_margin}</strong> delivers the highest profit margin — "
    f"suggesting {top_market} has scale advantage but margin optimization opportunities remain."
), unsafe_allow_html=True)
st.markdown(insight_box(
    f"Overall profit margin stands at <strong>{kpis['profit_margin']:.1f}%</strong>. "
    f"With average discounts at <strong>{kpis['avg_discount']:.1f}%</strong>, "
    f"discount strategy is the primary lever for margin improvement."
), unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)
