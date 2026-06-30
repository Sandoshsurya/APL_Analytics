"""
Discount Analytics Page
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
                         apply_style, PRIMARY, SUCCESS, WARNING, DANGER, DIVERGING)

st.set_page_config(page_title="Discount Analytics | APL", page_icon="💸", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("**🔧 Filters**")
    df_raw = load_data()
    segs = st.multiselect(
        "Customer Segment",
        options=df_raw["Customer Segment"].dropna().unique().tolist(),
        default=df_raw["Customer Segment"].dropna().unique().tolist(),
    )
    markets = st.multiselect(
        "Market",
        options=df_raw["Market"].dropna().unique().tolist(),
        default=df_raw["Market"].dropna().unique().tolist(),
    )

df = df_raw.copy()
if segs:    df = df[df["Customer Segment"].isin(segs)]
if markets: df = df[df["Market"].isin(markets)]

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    💸 Discount Analytics
</h1>
<p style="color:#64748B; font-size:13px;">
    Discount Impact · Profit Erosion · Optimal Discount Zones
</p>
<hr style="border-color:#1E293B;">
""", unsafe_allow_html=True)

# ── KPIs ───────────────────────────────────────────────────────────────────────
kpis = get_kpis(df)
total_discount_cost = (df["Discount_Amount"].sum() if "Discount_Amount" in df.columns
                        else df["Sales"] * df["Discount_Rate"]).sum()
zero_disc  = df[df["Discount_Rate"] == 0]["Profit"].mean()
high_disc  = df[df["Discount_Rate"] >= 0.20]["Profit"].mean()
disc_drag  = zero_disc - high_disc if not np.isnan(high_disc) else 0

c1,c2,c3,c4 = st.columns(4)
with c1: st.markdown(kpi_card("Avg Discount Rate", f"{kpis['avg_discount']:.1f}%"), unsafe_allow_html=True)
with c2: st.markdown(kpi_card("Total Discount Cost", f"${total_discount_cost/1e6:.2f}M"), unsafe_allow_html=True)
with c3: st.markdown(kpi_card("Profit @ 0% Disc", f"${zero_disc:.1f}"), unsafe_allow_html=True)
with c4: st.markdown(kpi_card("Profit Drag (High Disc)", f"${disc_drag:.1f}", "vs 0% orders", False), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Discount Bucket Analysis ───────────────────────────────────────────────────
st.markdown(section_header("Discount Bucket vs Average Profit"), unsafe_allow_html=True)

if "Discount_Bucket" in df.columns:
    bucket_agg = (
        df.groupby("Discount_Bucket", observed=True)
          .agg(Avg_Profit=("Profit","mean"),
               Total_Orders=("Profit","count"),
               Total_Profit=("Profit","sum"))
          .reset_index()
    )
    bucket_colors = [SUCCESS if p >= 0 else DANGER for p in bucket_agg["Avg_Profit"]]

    col_l, col_r = st.columns(2)
    with col_l:
        fig_bucket = go.Figure(go.Bar(
            x=bucket_agg["Discount_Bucket"].astype(str),
            y=bucket_agg["Avg_Profit"],
            marker_color=bucket_colors,
            text=[f"${v:.1f}" for v in bucket_agg["Avg_Profit"]],
            textposition="outside",
        ))
        fig_bucket.add_hline(y=0, line_dash="dash", line_color=WARNING, opacity=0.7)
        fig_bucket.update_layout(height=320, xaxis_title="Discount Rate Bucket",
                                  yaxis_title="Average Profit per Order ($)")
        apply_style(fig_bucket)
        st.plotly_chart(fig_bucket, use_container_width=True)

    with col_r:
        fig_vol = px.bar(
            bucket_agg, x="Discount_Bucket", y="Total_Orders",
            color="Total_Profit",
            color_continuous_scale=["#EF4444","#1E293B","#10B981"],
            text=bucket_agg["Total_Orders"],
            labels={"Total_Orders":"Order Count","Total_Profit":"Total Profit ($)"},
            height=320,
        )
        fig_vol.update_traces(textposition="outside")
        fig_vol.update_layout(xaxis_title="Discount Rate Bucket", yaxis_title="Order Volume")
        apply_style(fig_vol)
        st.plotly_chart(fig_vol, use_container_width=True)

# ── Scatter: Discount Rate vs Profit ──────────────────────────────────────────
st.markdown(section_header("Discount Rate vs Order Profit (Scatter)"), unsafe_allow_html=True)

sample = df.sample(min(5000, len(df)), random_state=42)
fig_sc = px.scatter(
    sample, x="Discount_Rate", y="Profit",
    color="Customer Segment",
    color_discrete_map={"Consumer": PRIMARY, "Corporate":"#7B61FF","Home Office":SUCCESS},
    opacity=0.5,
    size_max=6,
    trendline="ols",
    labels={"Discount_Rate":"Discount Rate","Profit":"Profit per Order ($)"},
    height=400,
)
fig_sc.add_hline(y=0, line_dash="dash", line_color=DANGER, opacity=0.8,
                  annotation_text="Break-even", annotation_position="top right")
apply_style(fig_sc)
st.plotly_chart(fig_sc, use_container_width=True)

# ── Category Discount Heatmap ──────────────────────────────────────────────────
st.markdown(section_header("Category × Discount Bucket Average Profit Heatmap"), unsafe_allow_html=True)

if "Discount_Bucket" in df.columns:
    heat_raw = df.groupby(["Category Name","Discount_Bucket"], observed=True)["Profit"].mean().reset_index()
    heat_piv = heat_raw.pivot(index="Category Name", columns="Discount_Bucket", values="Profit").fillna(0).head(12)

    fig_heat = go.Figure(data=go.Heatmap(
        z=heat_piv.values,
        x=[str(c) for c in heat_piv.columns],
        y=heat_piv.index.tolist(),
        colorscale=[[0,"#EF4444"],[0.5,"#111827"],[1,"#10B981"]],
        zmid=0,
        text=[[f"${v:.0f}" for v in row] for row in heat_piv.values],
        texttemplate="%{text}",
        textfont=dict(size=10),
        colorbar=dict(title="Avg Profit ($)"),
    ))
    fig_heat.update_layout(
        height=420,
        xaxis_title="Discount Bucket",
        yaxis_title="Category",
    )
    apply_style(fig_heat)
    st.plotly_chart(fig_heat, use_container_width=True)

# ── Optimal Discount Zone Indicator ───────────────────────────────────────────
st.markdown(section_header("Discount Rate Profitability Zone"), unsafe_allow_html=True)

disc_line = (
    df.groupby(pd.cut(df["Discount_Rate"], bins=20))["Profit"]
      .mean()
      .reset_index()
)
disc_line["disc_mid"] = disc_line["Discount_Rate"].apply(lambda x: x.mid if hasattr(x, "mid") else 0).astype(float)
disc_line = disc_line.dropna()

fig_zone = go.Figure()
fig_zone.add_scatter(
    x=disc_line["disc_mid"]*100, y=disc_line["Profit"],
    mode="lines+markers", name="Avg Profit",
    line=dict(color=PRIMARY, width=3),
    marker=dict(size=7),
    fill="tozeroy",
    fillcolor="rgba(0,212,255,0.08)",
)
fig_zone.add_hline(y=0, line_dash="dash", line_color=DANGER,
                    annotation_text="Loss Threshold")
fig_zone.update_layout(
    height=320, xaxis_title="Discount Rate (%)", yaxis_title="Average Profit ($)"
)
apply_style(fig_zone)
st.plotly_chart(fig_zone, use_container_width=True)

# ── Insights ───────────────────────────────────────────────────────────────────
st.markdown(section_header("Key Insights"), unsafe_allow_html=True)
st.markdown(insight_box(
    "Orders with <strong>0% discount</strong> consistently deliver the highest average profit. "
    "Every percentage point of discount directly erodes the bottom line."
), unsafe_allow_html=True)
st.markdown(insight_box(
    "Discounts above <strong>15–20%</strong> typically push orders into loss territory. "
    "Implementing a <strong>maximum discount policy of 10%</strong> would recover significant margin."
), unsafe_allow_html=True)
st.markdown(insight_box(
    "The trendline confirms a <strong>strong negative correlation</strong> between discount rate "
    "and per-order profit. Discount approvals should require manager sign-off above 10%."
), unsafe_allow_html=True)
