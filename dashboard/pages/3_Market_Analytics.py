"""
Market Analytics Page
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
                         MARKET_COLORS, BLUE_SCALE, DIVERGING)

st.set_page_config(page_title="Market Analytics | APL", page_icon="🌍", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("**🔧 Filters**")
    df_raw = load_data()
    markets = st.multiselect(
        "Markets",
        options=df_raw["Market"].dropna().unique().tolist(),
        default=df_raw["Market"].dropna().unique().tolist(),
    )
    top_countries = st.slider("Top N Countries", 5, 20, 10)

df = df_raw.copy()
if markets: df = df[df["Market"].isin(markets)]

kpis = get_kpis(df)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    🌍 Market Analytics
</h1>
<p style="color:#64748B; font-size:13px;">
    Geographic Revenue · Regional Profit · Country-Level Deep Dive
</p>
<hr style="border-color:#1E293B;">
""", unsafe_allow_html=True)

# ── KPIs ───────────────────────────────────────────────────────────────────────
c1,c2,c3,c4 = st.columns(4)
n_countries = df["Order Country"].nunique() if "Order Country" in df.columns else 0
n_regions   = df["Order Region"].nunique()  if "Order Region"  in df.columns else 0
with c1: st.markdown(kpi_card("Markets",       f"{df['Market'].nunique()}"),               unsafe_allow_html=True)
with c2: st.markdown(kpi_card("Countries",     f"{n_countries}"),                           unsafe_allow_html=True)
with c3: st.markdown(kpi_card("Regions",       f"{n_regions}"),                             unsafe_allow_html=True)
with c4: st.markdown(kpi_card("Total Revenue", f"${kpis['total_revenue']/1e6:.2f}M"),      unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Market Funnel Waterfall ────────────────────────────────────────────────────
st.markdown(section_header("Market Profit Contribution (Waterfall)"), unsafe_allow_html=True)

mkt_agg = (
    df.groupby("Market")
      .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
      .reset_index()
      .sort_values("Profit", ascending=False)
)
mkt_agg["Margin"] = mkt_agg["Profit"] / mkt_agg["Revenue"] * 100

wf_colors = [SUCCESS if p > 0 else DANGER for p in mkt_agg["Profit"]]
fig_wf = go.Figure(go.Bar(
    x=mkt_agg["Market"],
    y=mkt_agg["Profit"] / 1e3,
    marker_color=wf_colors,
    text=[f"${v:.1f}K" for v in mkt_agg["Profit"] / 1e3],
    textposition="outside",
    textfont_size=12,
))
fig_wf.update_layout(height=320, yaxis_title="Profit ($K)")
apply_style(fig_wf)
st.plotly_chart(fig_wf, use_container_width=True)

# ── Choropleth World Map ───────────────────────────────────────────────────────
if "Order Country" in df.columns:
    st.markdown(section_header("World Revenue Map"), unsafe_allow_html=True)

    country_agg = (
        df.groupby("Order Country")
          .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
          .reset_index()
    )
    country_agg["Margin"] = country_agg["Profit"] / country_agg["Revenue"] * 100

    fig_map = px.choropleth(
        country_agg,
        locations="Order Country",
        locationmode="country names",
        color="Revenue",
        hover_name="Order Country",
        hover_data={"Profit":":.0f","Margin":":.1f"},
        color_continuous_scale=BLUE_SCALE,
        labels={"Revenue":"Revenue ($)"},
        height=440,
    )
    fig_map.update_layout(
        geo=dict(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=True,
                 coastlinecolor="#1E293B", showland=True, landcolor="#111827",
                 showocean=True, oceancolor="#0A0E1A"),
        margin=dict(l=0,r=0,t=0,b=0),
    )
    apply_style(fig_map)
    st.plotly_chart(fig_map, use_container_width=True)

# ── Region Bar + Country Top-N ─────────────────────────────────────────────────
col_l, col_r = st.columns(2)

with col_l:
    st.markdown(section_header("Region Profit Breakdown"), unsafe_allow_html=True)
    if "Order Region" in df.columns:
        reg_agg = (
            df.groupby("Order Region")
              .agg(Revenue=("Sales","sum"), Profit=("Profit","sum"))
              .reset_index()
              .sort_values("Profit", ascending=True)
        )
        fig_reg = px.bar(
            reg_agg, x="Profit", y="Order Region", orientation="h",
            color="Profit",
            color_continuous_scale=["#EF4444","#111827","#10B981"],
            text=reg_agg["Profit"].map(lambda x: f"${x:,.0f}"),
            height=380,
        )
        fig_reg.update_traces(textposition="outside", textfont_size=9)
        fig_reg.update_layout(yaxis_title="", xaxis_title="Profit ($)", showlegend=False)
        apply_style(fig_reg)
        st.plotly_chart(fig_reg, use_container_width=True)

with col_r:
    st.markdown(section_header(f"Top {top_countries} Countries by Revenue"), unsafe_allow_html=True)
    if "Order Country" in df.columns:
        top_cty = country_agg.sort_values("Revenue", ascending=True).tail(top_countries)
        fig_cty = px.bar(
            top_cty, x="Revenue", y="Order Country", orientation="h",
            color="Margin",
            color_continuous_scale=["#EF4444","#F59E0B","#10B981"],
            text=top_cty["Revenue"].map(lambda x: f"${x/1e3:.0f}K"),
            height=380,
        )
        fig_cty.update_traces(textposition="outside", textfont_size=9)
        fig_cty.update_layout(yaxis_title="", xaxis_title="Revenue ($)", showlegend=False)
        apply_style(fig_cty)
        st.plotly_chart(fig_cty, use_container_width=True)

# ── Market × Segment Revenue Heatmap ──────────────────────────────────────────
st.markdown(section_header("Market × Customer Segment Revenue Heatmap"), unsafe_allow_html=True)

heat_df = df.pivot_table(
    index="Market", columns="Customer Segment",
    values="Sales", aggfunc="sum"
).fillna(0)

fig_heat = go.Figure(data=go.Heatmap(
    z=heat_df.values / 1e6,
    x=heat_df.columns.tolist(),
    y=heat_df.index.tolist(),
    colorscale=BLUE_SCALE,
    text=[[f"${v:.2f}M" for v in row] for row in heat_df.values / 1e6],
    texttemplate="%{text}",
    textfont=dict(size=13),
    colorbar=dict(title="Revenue ($M)"),
))
fig_heat.update_layout(height=280)
apply_style(fig_heat)
st.plotly_chart(fig_heat, use_container_width=True)

# ── Insights ───────────────────────────────────────────────────────────────────
st.markdown(section_header("Key Insights"), unsafe_allow_html=True)
top_mkt  = mkt_agg.loc[mkt_agg["Revenue"].idxmax(), "Market"]
best_mgn = mkt_agg.loc[mkt_agg["Margin"].idxmax(),  "Market"]
worst_mkt = mkt_agg.loc[mkt_agg["Profit"].idxmin(), "Market"]

st.markdown(insight_box(
    f"<strong>{top_mkt}</strong> drives the highest total revenue globally. "
    f"Operational efficiency improvements here will have the largest absolute impact on profits."
), unsafe_allow_html=True)
st.markdown(insight_box(
    f"<strong>{best_mgn}</strong> achieves the best profit margin. "
    f"Study and replicate its operational model in lower-margin markets."
), unsafe_allow_html=True)
if mkt_agg.loc[mkt_agg["Market"] == worst_mkt, "Profit"].values[0] < 0:
    st.markdown(insight_box(
        f"<strong>{worst_mkt}</strong> is operating at a <strong style='color:#EF4444'>loss</strong>. "
        f"Immediate cost-structure review and product mix optimisation is critical."
    ), unsafe_allow_html=True)
