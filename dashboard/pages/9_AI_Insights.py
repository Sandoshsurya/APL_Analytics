"""
Page 9 – AI Executive Insights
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
                        apply_style, PRIMARY, SUCCESS, WARNING, DANGER)

st.set_page_config(page_title="AI Insights | APL", page_icon="🤖", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

df_raw = load_data()

st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    🤖 AI Executive Insights
</h1>
<p style="color:#64748B; font-size:13px;">
    Automated Business Intelligence · Data-Driven Recommendations
</p>
<hr style="border-color:#1E293B; margin-bottom:20px;">
""", unsafe_allow_html=True)

# ── Compute all insights ──────────────────────────────────────────────────────
@st.cache_data
def compute_insights(df):
    insights = {}

    # Market analysis
    market_agg = df.groupby("Market").agg(
        Revenue=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Sales", "count"),
    ).reset_index()
    market_agg["Margin"] = market_agg["Profit"] / market_agg["Revenue"] * 100

    insights["best_market"]   = market_agg.loc[market_agg["Profit"].idxmax(), "Market"]
    insights["best_market_profit"] = market_agg["Profit"].max()
    insights["worst_market"]  = market_agg.loc[market_agg["Profit"].idxmin(), "Market"]
    insights["worst_market_profit"] = market_agg["Profit"].min()
    insights["market_agg"] = market_agg

    # Category analysis
    if "Category Name" in df.columns:
        cat_agg = df.groupby("Category Name").agg(
            Revenue=("Sales", "sum"),
            Profit=("Profit", "sum"),
        ).reset_index()
        cat_agg["Margin"] = cat_agg["Profit"] / cat_agg["Revenue"] * 100
        insights["best_category"]  = cat_agg.loc[cat_agg["Profit"].idxmax(), "Category Name"]
        insights["worst_category"] = cat_agg.loc[cat_agg["Margin"].idxmin(), "Category Name"]
        insights["cat_agg"] = cat_agg
    else:
        insights["best_category"]  = "N/A"
        insights["worst_category"] = "N/A"
        insights["cat_agg"] = pd.DataFrame()

    # Top customers
    if "Customer Id" in df.columns:
        cust_agg = df.groupby("Customer Id")["Profit"].sum().reset_index()
        insights["top_customer"]   = cust_agg.loc[cust_agg["Profit"].idxmax(), "Customer Id"]
        insights["top_cust_profit"] = cust_agg["Profit"].max()
        insights["top_customers"]  = cust_agg.nlargest(5, "Profit")

    # Discount impact
    disc_agg = df.groupby("Discount_Bucket", observed=True).agg(
        Profit=("Profit", "mean"),
        Orders=("Sales", "count"),
    ).reset_index()
    insights["disc_agg"] = disc_agg

    best_disc_idx = disc_agg["Profit"].idxmax()
    insights["best_discount_bucket"] = str(disc_agg.loc[best_disc_idx, "Discount_Bucket"])

    # Late delivery %
    if "Late_Risk" in df.columns:
        insights["late_pct"] = df["Late_Risk"].mean() * 100
    else:
        insights["late_pct"] = 0

    # Shipping mode best
    ship_agg = df.groupby("Shipping Mode").agg(Profit=("Profit","sum")).reset_index()
    insights["best_ship"] = ship_agg.loc[ship_agg["Profit"].idxmax(), "Shipping Mode"]

    return insights

with st.spinner("Generating AI insights..."):
    ins = compute_insights(df_raw)

kpis = get_kpis(df_raw)

# ── Summary Cards ─────────────────────────────────────────────────────────────
st.markdown(section_header("Executive Summary Cards"), unsafe_allow_html=True)

cards = [
    ("🏆 Best Market",        ins["best_market"],      f"${ins['best_market_profit']/1e6:.2f}M Profit",  SUCCESS),
    ("⚠️ Worst Market",       ins["worst_market"],     f"${ins['worst_market_profit']/1e3:.0f}K Profit", DANGER),
    ("📦 Best Category",      ins["best_category"],    "Highest Profitability",                           PRIMARY),
    ("📉 Weak Category",      ins["worst_category"],   "Lowest Margin",                                   WARNING),
    ("🚚 Best Shipping",      ins["best_ship"],        "Top Profit Mode",                                 SUCCESS),
    ("⏰ Late Delivery Rate", f"{ins['late_pct']:.1f}%","Requires attention" if ins["late_pct"]>50 else "Under control",
     DANGER if ins["late_pct"] > 50 else SUCCESS),
]

col1, col2, col3 = st.columns(3)
for i, (label, val, delta, color) in enumerate(cards):
    col = [col1, col2, col3][i % 3]
    with col:
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 3px solid {color}; margin-bottom:16px;">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value" style="font-size:18px; color:{color};">{val}</div>
            <div class="kpi-delta">{delta}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts Row ────────────────────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header("Market Profit Ranking"), unsafe_allow_html=True)
    mdf = ins["market_agg"].sort_values("Profit", ascending=True)
    colors = [DANGER if p < 0 else SUCCESS for p in mdf["Profit"]]
    fig_m = go.Figure(go.Bar(
        x=mdf["Profit"] / 1e6, y=mdf["Market"],
        orientation="h",
        marker_color=colors,
        text=mdf["Profit"].map(lambda x: f"${x/1e6:.2f}M"),
        textposition="outside",
    ))
    apply_style(fig_m)
    fig_m.update_layout(height=300, xaxis_title="Profit ($M)")
    st.plotly_chart(fig_m, use_container_width=True)

with col_r:
    st.markdown(section_header("Discount Rate vs Avg Profit"), unsafe_allow_html=True)
    ddf = ins["disc_agg"].dropna(subset=["Discount_Bucket"])
    fig_d = px.bar(
        ddf, x="Discount_Bucket", y="Profit",
        color="Profit",
        color_continuous_scale=[DANGER, WARNING, SUCCESS],
        labels={"Profit": "Avg Profit ($)", "Discount_Bucket": "Discount Range"},
        text=ddf["Profit"].map("${:.0f}".format),
    )
    fig_d.update_traces(textposition="outside")
    apply_style(fig_d)
    fig_d.update_layout(height=300, coloraxis_showscale=False)
    st.plotly_chart(fig_d, use_container_width=True)

# ── Category Breakdown ────────────────────────────────────────────────────────
if not ins["cat_agg"].empty:
    st.markdown(section_header("Category Performance"), unsafe_allow_html=True)
    cdf = ins["cat_agg"].sort_values("Margin", ascending=True)
    fig_cat = px.bar(
        cdf, x="Margin", y="Category Name", orientation="h",
        color="Margin",
        color_continuous_scale=[DANGER, WARNING, SUCCESS],
        text=cdf["Margin"].map("{:.1f}%".format),
        labels={"Margin": "Profit Margin (%)", "Category Name": ""},
    )
    fig_cat.update_traces(textposition="outside")
    apply_style(fig_cat)
    fig_cat.update_layout(height=max(250, len(cdf) * 40), coloraxis_showscale=False)
    st.plotly_chart(fig_cat, use_container_width=True)

# ── AI Recommendations ────────────────────────────────────────────────────────
st.markdown(section_header("🤖 AI Recommendations"), unsafe_allow_html=True)

best_disc = ins["best_discount_bucket"]
late_pct  = ins["late_pct"]

recommendations = [
    (
        "💰 Profit Improvement",
        f"Focus resources on <strong>{ins['best_market']}</strong> — it generates the highest profit. "
        f"Reduce exposure to <strong>{ins['worst_market']}</strong> or investigate root causes of low/negative profitability."
    ),
    (
        "🎯 Discount Strategy",
        f"The <strong>{best_disc}</strong> discount bucket generates the highest average profit. "
        f"Avoid discounts above 20% as they consistently erode margins without proportional volume gains."
    ),
    (
        "📦 Category Focus",
        f"<strong>{ins['best_category']}</strong> is the top-performing category — increase inventory and marketing spend. "
        f"Review <strong>{ins['worst_category']}</strong> for potential discontinuation or price revision."
    ),
    (
        "🚚 Delivery Risk",
        f"Late delivery rate is <strong>{late_pct:.1f}%</strong>. "
        + ("This is critically high — prioritize shipping SLA audits and carrier performance reviews." if late_pct > 50
           else "This is within acceptable range but monitor Standard Class shipments which carry higher risk.")
    ),
    (
        "👥 Customer Retention",
        f"Top customer drives <strong>${ins.get('top_cust_profit', 0)/1e3:.1f}K</strong> in profit. "
        f"Implement VIP loyalty tiers for top 10% of customers to protect and grow this revenue."
    ),
    (
        "📈 Revenue Growth",
        f"Overall profit margin is <strong>{kpis['profit_margin']:.1f}%</strong>. "
        f"A 2pp margin improvement through discount reduction and category mix optimization "
        f"could add <strong>${kpis['total_revenue']*0.02/1e6:.2f}M</strong> in profit annually."
    ),
]

for title, text in recommendations:
    st.markdown(f"""
    <div class="insight-box">
        <strong>{title}</strong><br>
        {text}
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)
