"""
Product Analytics Page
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
                         apply_style, PRIMARY, SUCCESS, WARNING, DANGER,
                         BLUE_SCALE, GREEN_SCALE, PURPLE_SCALE)

st.set_page_config(page_title="Product Analytics | APL", page_icon="📦", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("**🔧 Filters**")
    df_raw = load_data()
    cats = st.multiselect(
        "Category",
        options=df_raw["Category Name"].dropna().unique().tolist(),
        default=df_raw["Category Name"].dropna().unique().tolist()[:8],
    )
    top_n = st.slider("Top N Products", 5, 25, 10)

df = df_raw.copy()
if cats: df = df[df["Category Name"].isin(cats)]

kpis = get_kpis(df)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    📦 Product Analytics
</h1>
<p style="color:#64748B; font-size:13px;">
    Category Performance · Product Profitability · Price vs Margin Scatter
</p>
<hr style="border-color:#1E293B;">
""", unsafe_allow_html=True)

# ── KPIs ───────────────────────────────────────────────────────────────────────
c1,c2,c3,c4 = st.columns(4)
n_products = df["Product Name"].nunique() if "Product Name" in df.columns else 0
n_cats     = df["Category Name"].nunique()
with c1: st.markdown(kpi_card("Unique Products",  f"{n_products:,}"),                       unsafe_allow_html=True)
with c2: st.markdown(kpi_card("Categories",       f"{n_cats}"),                              unsafe_allow_html=True)
with c3: st.markdown(kpi_card("Total Revenue",    f"${kpis['total_revenue']/1e6:.2f}M"),    unsafe_allow_html=True)
with c4: st.markdown(kpi_card("Profit Margin",    f"{kpis['profit_margin']:.1f}%"),          unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Category Treemap ──────────────────────────────────────────────────────────
st.markdown(section_header("Category Revenue Treemap"), unsafe_allow_html=True)

cat_agg = (
    df.groupby("Category Name")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
      .reset_index()
)
cat_agg["Margin"] = cat_agg["Profit"] / cat_agg["Revenue"] * 100

fig_tree = px.treemap(
    cat_agg, path=["Category Name"], values="Revenue",
    color="Margin",
    color_continuous_scale=["#EF4444","#1E293B","#10B981"],
    color_continuous_midpoint=0,
    custom_data=["Margin","Profit"],
)
fig_tree.update_traces(
    texttemplate="<b>%{label}</b><br>$%{value:,.0f}<br>Margin: %{customdata[0]:.1f}%",
    textfont_size=11,
)
fig_tree.update_layout(height=380, margin=dict(l=10,r=10,t=10,b=10))
apply_style(fig_tree)
st.plotly_chart(fig_tree, use_container_width=True)

# ── Top Products bar + Category waterfall ─────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header(f"Top {top_n} Products by Profit"), unsafe_allow_html=True)
    prod_agg = (
        df.groupby("Product Name")
          .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
          .reset_index()
          .sort_values("Profit", ascending=False)
          .head(top_n)
    )
    fig_prod = px.bar(
        prod_agg.sort_values("Profit"), x="Profit", y="Product Name",
        orientation="h",
        color="Profit",
        color_continuous_scale=GREEN_SCALE,
        text=prod_agg.sort_values("Profit")["Profit"].map(lambda x: f"${x:,.0f}"),
        height=max(300, top_n*28),
    )
    fig_prod.update_traces(textposition="outside", textfont_size=10)
    fig_prod.update_layout(yaxis_title="", xaxis_title="Profit ($)", showlegend=False)
    apply_style(fig_prod)
    st.plotly_chart(fig_prod, use_container_width=True)

with col_r:
    st.markdown(section_header("Category Profit Margin (%)"), unsafe_allow_html=True)
    cat_sorted = cat_agg.sort_values("Margin", ascending=True)
    bar_colors = [SUCCESS if m >= 0 else DANGER for m in cat_sorted["Margin"]]

    fig_margin = go.Figure(go.Bar(
        x=cat_sorted["Margin"],
        y=cat_sorted["Category Name"],
        orientation="h",
        marker_color=bar_colors,
        text=[f"{m:.1f}%" for m in cat_sorted["Margin"]],
        textposition="outside",
        textfont_size=10,
    ))
    fig_margin.update_layout(height=max(300, len(cat_sorted)*28),
                              xaxis_title="Profit Margin (%)", yaxis_title="")
    apply_style(fig_margin)
    st.plotly_chart(fig_margin, use_container_width=True)

# ── Price vs Margin Scatter ────────────────────────────────────────────────────
st.markdown(section_header("Product Price vs Profit Margin Scatter"), unsafe_allow_html=True)

scatter_df = (
    df.groupby("Product Name")
      .agg(Price=("Product Price","mean"),
           Margin=("Profit_Margin_Pct","mean"),
           Revenue=("Sales","sum"),
           Profit=("Profit","sum"))
      .reset_index()
      .dropna(subset=["Price","Margin"])
)
scatter_df = scatter_df[(scatter_df["Margin"] > -200) & (scatter_df["Margin"] < 200)]

fig_scatter = px.scatter(
    scatter_df, x="Price", y="Margin",
    size="Revenue", color="Profit",
    color_continuous_scale=["#EF4444","#111827","#10B981"],
    hover_name="Product Name",
    labels={"Price":"Product Price ($)","Margin":"Profit Margin (%)","Revenue":"Revenue (bubble size)"},
    size_max=40, opacity=0.8,
    height=420,
)
fig_scatter.add_hline(y=0, line_dash="dash", line_color="#EF4444", opacity=0.6,
                       annotation_text="Break-even", annotation_position="bottom right")
apply_style(fig_scatter)
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Category × Segment Heatmap ────────────────────────────────────────────────
st.markdown(section_header("Category × Customer Segment Profit Heatmap"), unsafe_allow_html=True)

heat_data = df.pivot_table(
    index="Category Name", columns="Customer Segment",
    values="Profit", aggfunc="sum"
).fillna(0).head(12)

fig_heat = go.Figure(data=go.Heatmap(
    z=heat_data.values / 1000,
    x=heat_data.columns.tolist(),
    y=heat_data.index.tolist(),
    colorscale=[[0,"#EF4444"],[0.5,"#111827"],[1,"#10B981"]],
    text=[[f"${v:.1f}K" for v in row] for row in heat_data.values / 1000],
    texttemplate="%{text}",
    textfont=dict(size=11),
    colorbar=dict(title="Profit ($K)"),
))
fig_heat.update_layout(height=420)
apply_style(fig_heat)
st.plotly_chart(fig_heat, use_container_width=True)

# ── Insights ───────────────────────────────────────────────────────────────────
st.markdown(section_header("Key Insights"), unsafe_allow_html=True)
best_cat  = cat_agg.loc[cat_agg["Profit"].idxmax(),  "Category Name"]
worst_cat = cat_agg.loc[cat_agg["Margin"].idxmin(), "Category Name"]

st.markdown(insight_box(
    f"<strong>{best_cat}</strong> is the highest absolute profit-generating category. "
    f"Marketing investment in this category will yield the best ROI."
), unsafe_allow_html=True)
st.markdown(insight_box(
    f"<strong>{worst_cat}</strong> shows the weakest profit margin. "
    f"Review pricing strategy or discount policy for this category immediately."
), unsafe_allow_html=True)
st.markdown(insight_box(
    "High-priced products do not automatically guarantee high margins — "
    "the scatter plot reveals several expensive items operating below break-even. "
    "A <strong>price-to-margin audit</strong> is recommended."
), unsafe_allow_html=True)
