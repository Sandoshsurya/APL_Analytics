"""
Customer Analytics Page
APL Logistics Supply Chain Analytics
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from src.data_loader import load_data, get_kpis
from src.styles import (KPI_CSS, kpi_card, insight_box, section_header,
                         apply_style, PRIMARY, SUCCESS, WARNING, SEGMENT_COLORS,
                         PURPLE_SCALE, DIVERGING)

st.set_page_config(page_title="Customer Analytics | APL", page_icon="👥", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

# ── Sidebar Filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("**🔧 Filters**")
    df_raw = load_data()
    seg_filter = st.multiselect(
        "Customer Segment",
        options=df_raw["Customer Segment"].dropna().unique().tolist(),
        default=df_raw["Customer Segment"].dropna().unique().tolist(),
    )
    ship_filter = st.multiselect(
        "Shipping Mode",
        options=df_raw["Shipping Mode"].dropna().unique().tolist(),
        default=df_raw["Shipping Mode"].dropna().unique().tolist(),
    )

df = df_raw.copy()
if seg_filter:  df = df[df["Customer Segment"].isin(seg_filter)]
if ship_filter: df = df[df["Shipping Mode"].isin(ship_filter)]

kpis = get_kpis(df)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    👥 Customer Analytics
</h1>
<p style="color:#64748B; font-size:13px;">
    Segment Performance · Customer Value · Retention Signals
</p>
<hr style="border-color:#1E293B;">
""", unsafe_allow_html=True)

# ── KPI Cards ──────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1: st.markdown(kpi_card("Unique Customers", f"{kpis['unique_customers']:,}"), unsafe_allow_html=True)
with c2: st.markdown(kpi_card("Total Revenue",    f"${kpis['total_revenue']/1e6:.2f}M"), unsafe_allow_html=True)
with c3: st.markdown(kpi_card("Avg Revenue/Customer",
    f"${kpis['total_revenue']/max(kpis['unique_customers'],1):.0f}"), unsafe_allow_html=True)
with c4: st.markdown(kpi_card("Profitable Orders", f"{kpis['profitable_orders']:.1f}%"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Segment Revenue + Profit ───────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header("Revenue & Profit by Segment"), unsafe_allow_html=True)
    seg_agg = (
        df.groupby("Customer Segment")
          .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Orders=("Sales","count"))
          .reset_index()
    )
    seg_agg["Margin"] = seg_agg["Profit"] / seg_agg["Revenue"] * 100
    colors = [SEGMENT_COLORS.get(s, PRIMARY) for s in seg_agg["Customer Segment"]]
    fig_seg = go.Figure()
    fig_seg.add_bar(x=seg_agg["Customer Segment"], y=seg_agg["Revenue"]/1e6,
                     name="Revenue $M", marker_color=PRIMARY, opacity=0.8)
    fig_seg.add_bar(x=seg_agg["Customer Segment"], y=seg_agg["Profit"]/1e3,
                     name="Profit $K", marker_color=SUCCESS, opacity=0.8)
    fig_seg.update_layout(barmode="group", height=320, yaxis_title="Amount")
    apply_style(fig_seg)
    st.plotly_chart(fig_seg, use_container_width=True)

with col_r:
    st.markdown(section_header("Segment Market Share"), unsafe_allow_html=True)
    fig_pie = px.pie(
        seg_agg, names="Customer Segment", values="Revenue",
        color="Customer Segment",
        color_discrete_map=SEGMENT_COLORS,
        hole=0.5,
    )
    fig_pie.update_traces(
        textinfo="percent+label",
        textfont_size=13,
        marker=dict(line=dict(color="#0A0E1A", width=2)),
    )
    fig_pie.update_layout(height=320, showlegend=False)
    apply_style(fig_pie)
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Customer Tier Analysis ─────────────────────────────────────────────────────
if "Customer_Tier" in df.columns:
    st.markdown(section_header("Customer Value Tier Distribution"), unsafe_allow_html=True)
    tier_agg = (
        df.groupby("Customer_Tier")
          .agg(Customers=("Customer Id","nunique"),
               Revenue=("Sales","sum"),
               Profit=("Profit","sum"))
          .reset_index()
    )
    tier_agg["Avg_Revenue"] = tier_agg["Revenue"] / tier_agg["Customers"]
    tier_colors = {"Bronze":"#CD7F32","Silver":"#C0C0C0","Gold":"#FFD700","Platinum":"#00D4FF"}

    col_a, col_b = st.columns(2)
    with col_a:
        fig_tier = px.bar(
            tier_agg, x="Customer_Tier", y="Revenue",
            color="Customer_Tier",
            color_discrete_map=tier_colors,
            text=tier_agg["Revenue"].map(lambda x: f"${x/1e6:.2f}M"),
            height=300,
        )
        fig_tier.update_traces(textposition="outside")
        fig_tier.update_layout(showlegend=False, yaxis_title="Revenue ($)")
        apply_style(fig_tier)
        st.plotly_chart(fig_tier, use_container_width=True)

    with col_b:
        fig_avg = px.bar(
            tier_agg, x="Customer_Tier", y="Avg_Revenue",
            color="Customer_Tier",
            color_discrete_map=tier_colors,
            text=tier_agg["Avg_Revenue"].map(lambda x: f"${x:.0f}"),
            height=300,
            title="",
        )
        fig_avg.update_traces(textposition="outside")
        fig_avg.update_layout(showlegend=False, yaxis_title="Avg Revenue per Customer ($)")
        apply_style(fig_avg)
        st.plotly_chart(fig_avg, use_container_width=True)

# ── Segment × Shipping Mode Heatmap ───────────────────────────────────────────
st.markdown(section_header("Profit Heatmap: Segment × Shipping Mode"), unsafe_allow_html=True)

heat_df = df.pivot_table(
    index="Customer Segment", columns="Shipping Mode",
    values="Profit", aggfunc="sum"
).fillna(0)

fig_heat = go.Figure(data=go.Heatmap(
    z=heat_df.values / 1000,
    x=heat_df.columns.tolist(),
    y=heat_df.index.tolist(),
    colorscale=[[0,"#EF4444"],[0.5,"#111827"],[1,"#00D4FF"]],
    text=[[f"${v:.1f}K" for v in row] for row in heat_df.values / 1000],
    texttemplate="%{text}",
    textfont=dict(size=13),
    colorbar=dict(title="Profit ($K)"),
))
fig_heat.update_layout(height=280)
apply_style(fig_heat)
st.plotly_chart(fig_heat, use_container_width=True)

# ── Top Customers by Revenue ───────────────────────────────────────────────────
st.markdown(section_header("Top 15 Customers by Revenue"), unsafe_allow_html=True)

cust_agg = (
    df.groupby("Customer Id")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"), Orders=("Sales","count"))
      .reset_index()
      .sort_values("Revenue", ascending=False)
      .head(15)
)
cust_agg["Margin"] = cust_agg["Profit"] / cust_agg["Revenue"] * 100

fig_top = px.bar(
    cust_agg, x="Customer Id", y="Revenue",
    color="Margin",
    color_continuous_scale=["#EF4444","#F59E0B","#10B981"],
    text=cust_agg["Revenue"].map(lambda x: f"${x:,.0f}"),
    height=320,
)
fig_top.update_traces(textposition="outside", textfont_size=10)
fig_top.update_layout(xaxis_tickangle=-45, yaxis_title="Revenue ($)")
apply_style(fig_top)
st.plotly_chart(fig_top, use_container_width=True)

# ── Insights ───────────────────────────────────────────────────────────────────
st.markdown(section_header("Key Insights"), unsafe_allow_html=True)
top_seg = seg_agg.loc[seg_agg["Revenue"].idxmax(), "Customer Segment"]
top_seg_margin = seg_agg.loc[seg_agg["Margin"].idxmax(), "Customer Segment"]

st.markdown(insight_box(
    f"<strong>{top_seg}</strong> segment contributes the highest revenue. "
    f"However, <strong>{top_seg_margin}</strong> delivers the best profit margin — "
    f"prioritise quality orders from this segment over volume."
), unsafe_allow_html=True)
st.markdown(insight_box(
    "Platinum-tier customers generate disproportionately high revenue per head. "
    "A <strong>loyalty retention program</strong> for this tier could protect "
    "the top revenue concentration."
), unsafe_allow_html=True)
