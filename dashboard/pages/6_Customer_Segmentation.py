"""
Page 6 – Customer Segmentation (KMeans ML)
APL Logistics Supply Chain Analytics
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from src.data_loader import load_data
from src.styles import (KPI_CSS, kpi_card, insight_box, section_header,
                        apply_style, PRIMARY, SUCCESS, WARNING, DANGER, SECONDARY)

st.set_page_config(page_title="Customer Segmentation | APL", page_icon="🧠", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

# ── Load Data ────────────────────────────────────────────────────────────────
df_raw = load_data()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("**🔧 Filters**")
    market_filter = st.multiselect(
        "Market",
        options=df_raw["Market"].dropna().unique().tolist(),
        default=df_raw["Market"].dropna().unique().tolist(),
    )

df = df_raw[df_raw["Market"].isin(market_filter)] if market_filter else df_raw.copy()

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    🧠 Customer Segmentation
</h1>
<p style="color:#64748B; font-size:13px;">
    KMeans Clustering · 4 Segments · Behavioral Analysis
</p>
<hr style="border-color:#1E293B; margin-bottom:20px;">
""", unsafe_allow_html=True)

# ── Build Customer Aggregates ─────────────────────────────────────────────────
@st.cache_data
def get_customer_clusters(df):
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    cust = df.groupby("Customer Id").agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Avg_Discount=("Discount_Rate", "mean"),
        Order_Count=("Sales", "count"),
    ).reset_index().dropna()

    X = cust[["Total_Sales", "Total_Profit", "Avg_Discount"]].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    cust["Cluster"] = kmeans.fit_predict(X_scaled)

    # Label clusters by profit rank
    cluster_profit = cust.groupby("Cluster")["Total_Profit"].mean().sort_values(ascending=False)
    label_map = {
        cluster_profit.index[0]: "VIP Customers",
        cluster_profit.index[1]: "High Value",
        cluster_profit.index[2]: "Growth Customers",
        cluster_profit.index[3]: "At Risk",
    }
    cust["Segment"] = cust["Cluster"].map(label_map)
    return cust

with st.spinner("Running KMeans clustering..."):
    cust_df = get_customer_clusters(df)

SEGMENT_COLORS = {
    "VIP Customers":    "#00D4FF",
    "High Value":       "#10B981",
    "Growth Customers": "#F59E0B",
    "At Risk":          "#EF4444",
}

# ── KPI Cards ────────────────────────────────────────────────────────────────
st.markdown(section_header("Cluster Overview"), unsafe_allow_html=True)
cols = st.columns(4)
for i, (seg, color) in enumerate(SEGMENT_COLORS.items()):
    seg_df = cust_df[cust_df["Segment"] == seg]
    count = len(seg_df)
    avg_profit = seg_df["Total_Profit"].mean()
    with cols[i]:
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 3px solid {color};">
            <div class="kpi-label">{seg}</div>
            <div class="kpi-value">{count:,}</div>
            <div class="kpi-delta">Avg Profit: ${avg_profit:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row ───────────────────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header("Cluster Distribution"), unsafe_allow_html=True)
    dist = cust_df["Segment"].value_counts().reset_index()
    dist.columns = ["Segment", "Count"]
    fig_pie = px.pie(
        dist, names="Segment", values="Count",
        color="Segment",
        color_discrete_map=SEGMENT_COLORS,
        hole=0.45,
    )
    fig_pie.update_traces(textinfo="percent+label", textfont_size=12)
    apply_style(fig_pie)
    fig_pie.update_layout(height=360, showlegend=False)
    st.plotly_chart(fig_pie, use_container_width=True)

with col_r:
    st.markdown(section_header("Sales vs Profit Scatter"), unsafe_allow_html=True)
    fig_sc = px.scatter(
        cust_df,
        x="Total_Sales", y="Total_Profit",
        color="Segment",
        color_discrete_map=SEGMENT_COLORS,
        size="Order_Count",
        hover_data=["Customer Id", "Avg_Discount"],
        labels={"Total_Sales": "Total Sales ($)", "Total_Profit": "Total Profit ($)"},
        opacity=0.75,
    )
    apply_style(fig_sc)
    fig_sc.update_layout(height=360)
    st.plotly_chart(fig_sc, use_container_width=True)

# ── Segment Stats Table ───────────────────────────────────────────────────────
st.markdown(section_header("Segment Performance Summary"), unsafe_allow_html=True)
summary = cust_df.groupby("Segment").agg(
    Customers=("Customer Id", "count"),
    Avg_Sales=("Total_Sales", "mean"),
    Avg_Profit=("Total_Profit", "mean"),
    Avg_Discount=("Avg_Discount", "mean"),
    Avg_Orders=("Order_Count", "mean"),
).reset_index().round(2)
summary["Avg_Sales"]    = summary["Avg_Sales"].map("${:,.0f}".format)
summary["Avg_Profit"]   = summary["Avg_Profit"].map("${:,.0f}".format)
summary["Avg_Discount"] = summary["Avg_Discount"].map("{:.1%}".format)
summary["Avg_Orders"]   = summary["Avg_Orders"].map("{:.1f}".format)
st.dataframe(summary, use_container_width=True, hide_index=True)

# ── Top Customers per Segment ─────────────────────────────────────────────────
st.markdown(section_header("Top Customers per Segment"), unsafe_allow_html=True)
tabs = st.tabs(list(SEGMENT_COLORS.keys()))
for tab, seg in zip(tabs, SEGMENT_COLORS.keys()):
    with tab:
        top = (
            cust_df[cust_df["Segment"] == seg]
            .nlargest(10, "Total_Profit")[["Customer Id", "Total_Sales", "Total_Profit", "Order_Count"]]
            .reset_index(drop=True)
        )
        top["Total_Sales"]  = top["Total_Sales"].map("${:,.0f}".format)
        top["Total_Profit"] = top["Total_Profit"].map("${:,.0f}".format)
        st.dataframe(top, use_container_width=True, hide_index=True)

# ── Insights ─────────────────────────────────────────────────────────────────
st.markdown(section_header("Business Insights"), unsafe_allow_html=True)
vip_count = len(cust_df[cust_df["Segment"] == "VIP Customers"])
risk_count = len(cust_df[cust_df["Segment"] == "At Risk"])
total = len(cust_df)

st.markdown(insight_box(
    f"<strong>{vip_count:,} VIP Customers</strong> ({vip_count/total*100:.1f}% of base) drive the highest profitability. "
    f"Prioritize loyalty programs and dedicated account management for this group."
), unsafe_allow_html=True)

st.markdown(insight_box(
    f"<strong>{risk_count:,} At-Risk Customers</strong> ({risk_count/total*100:.1f}%) show low profit and high discounts. "
    f"Launch re-engagement campaigns or review discount policies for this segment."
), unsafe_allow_html=True)

st.markdown(insight_box(
    "Growth Customers show high order frequency but moderate profit — "
    "they are strong upsell targets for premium products or bundles."
), unsafe_allow_html=True)
