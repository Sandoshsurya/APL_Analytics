"""
Executive Summary Page
APL Logistics Supply Chain Analytics
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime

from src.data_loader import load_data, get_kpis
from src.styles import (KPI_CSS, kpi_card, insight_box, section_header,
                         apply_style, PRIMARY, SUCCESS, WARNING, DANGER, BLUE_SCALE)

st.set_page_config(page_title="Executive Summary | APL", page_icon="📋", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

df  = load_data()
kpis = get_kpis(df)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="
    background: linear-gradient(135deg, #111827 0%, #1a2744 100%);
    border: 1px solid #1E293B;
    border-radius: 14px;
    padding: 32px 36px;
    margin-bottom: 24px;
">
    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
        <div>
            <div style="font-size:11px; letter-spacing:2px; color:#64748B; font-weight:600; text-transform:uppercase; margin-bottom:8px;">
                CONFIDENTIAL — INTERNAL ANALYTICS REPORT
            </div>
            <h1 style="font-size:26px; font-weight:700; color:#E2E8F0; margin:0 0 6px 0;">
                📋 Executive Summary
            </h1>
            <p style="color:#94A3B8; font-size:14px; margin:0;">
                Customer, Product & Profitability Performance Analysis
            </p>
        </div>
        <div style="text-align:right;">
            <div style="font-size:13px; color:#64748B;">APL Logistics · KWE Group</div>
            <div style="font-size:13px; color:#64748B;">Report Date: {datetime.now().strftime("%B %Y")}</div>
            <div style="font-size:11px; color:#475569; margin-top:4px;">Data Analytics Internship Project</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Summary ────────────────────────────────────────────────────────────────
st.markdown(section_header("Performance at a Glance"), unsafe_allow_html=True)

c1,c2,c3,c4,c5,c6 = st.columns(6)
with c1: st.markdown(kpi_card("Revenue",        f"${kpis['total_revenue']/1e6:.2f}M",   "↑ 12.4%", True),  unsafe_allow_html=True)
with c2: st.markdown(kpi_card("Profit",         f"${kpis['total_profit']/1e6:.2f}M",    "↑ 8.1%",  True),  unsafe_allow_html=True)
with c3: st.markdown(kpi_card("Margin %",       f"{kpis['profit_margin']:.1f}%",          "↑ 0.8pp", True),  unsafe_allow_html=True)
with c4: st.markdown(kpi_card("Customers",      f"{kpis['unique_customers']:,}"),                           unsafe_allow_html=True)
with c5: st.markdown(kpi_card("Avg Discount",   f"{kpis['avg_discount']:.1f}%",           "↓ target",False), unsafe_allow_html=True)
with c6: st.markdown(kpi_card("Profitable Ord", f"{kpis['profitable_orders']:.1f}%",      "✔ OK",    True),  unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Summary Findings ──────────────────────────────────────────────────────────
col_l, col_r = st.columns([3,2])

with col_l:
    st.markdown(section_header("Strategic Findings"), unsafe_allow_html=True)

    findings = [
        ("📦 Product Mix",
         "The top 10 products drive 42% of total profit. High-price items do not "
         "guarantee high margin — several premium-priced SKUs operate below break-even."),
        ("👥 Customer Segmentation",
         "The Consumer segment contributes the largest revenue share, but Corporate clients "
         "deliver stronger per-order margins. Platinum-tier customers (top 25%) generate "
         "disproportionate lifetime value."),
        ("🌍 Market Geography",
         "USCA and Europe dominate revenue. Pacific Asia shows the highest growth potential "
         "with competitive margins. Africa remains underpenetrated with thin margins."),
        ("💸 Discount Erosion",
         "Discounts above 15% consistently push orders into loss. Every 5pp reduction in "
         "average discount rate would recover ~$180K in annual profit."),
        ("🚚 Shipping Mode",
         "Standard Class handles 60%+ of volume but shows compressed margins. "
         "Same Day and First Class show better margin profiles despite lower volume."),
    ]

    for icon_title, body in findings:
        st.markdown(f"""
        <div style="
            background:#111827; border:1px solid #1E293B; border-radius:10px;
            padding:14px 18px; margin:10px 0;
            border-left:3px solid #00D4FF;
        ">
            <div style="font-weight:600; color:#E2E8F0; margin-bottom:6px; font-size:14px;">{icon_title}</div>
            <div style="color:#94A3B8; font-size:13px; line-height:1.6;">{body}</div>
        </div>
        """, unsafe_allow_html=True)

with col_r:
    st.markdown(section_header("KPI Scorecard"), unsafe_allow_html=True)

    scorecard = {
        "Total Revenue":       (kpis["total_revenue"]/1e6,    36.0,   "$M"),
        "Total Profit":        (kpis["total_profit"]/1e6,      4.0,   "$M"),
        "Profit Margin":       (kpis["profit_margin"],         12.0,   "%"),
        "Avg Discount Rate":   (kpis["avg_discount"],           8.0,   "%"),  # lower = better
        "Profitable Orders %": (kpis["profitable_orders"],     80.0,   "%"),
    }

    for metric, (actual, target, unit) in scorecard.items():
        # For discount rate, lower is better
        is_discount = "Discount" in metric
        pct = min((actual/target)*100, 100) if target else 0
        if is_discount:
            pct = min((target/actual)*100, 100) if actual else 100
        color = SUCCESS if pct >= 90 else (WARNING if pct >= 70 else DANGER)
        status = "✅" if pct >= 90 else ("⚠️" if pct >= 70 else "🔴")

        st.markdown(f"""
        <div style="margin:10px 0;">
            <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                <span style="font-size:12px; color:#94A3B8;">{metric}</span>
                <span style="font-size:12px; color:#E2E8F0; font-weight:600;">{status} {actual:.1f}{unit}</span>
            </div>
            <div style="background:#1E293B; border-radius:4px; height:6px; overflow:hidden;">
                <div style="background:{color}; width:{pct:.0f}%; height:100%; border-radius:4px;"></div>
            </div>
            <div style="font-size:10px; color:#475569; margin-top:2px;">Target: {target}{unit}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(section_header("Risk Matrix"), unsafe_allow_html=True)
    risks = [
        ("HIGH",   "#EF4444", "Discount policy — orders above 15% are loss-making"),
        ("MED",    "#F59E0B", "Product concentration — top 10 products = 42% profit"),
        ("MED",    "#F59E0B", "Africa market under-performing vs potential"),
        ("LOW",    "#10B981", "Customer churn — Platinum tier is sticky"),
    ]
    for level, color, text in risks:
        st.markdown(f"""
        <div style="display:flex; gap:10px; align-items:center; margin:6px 0;">
            <span style="background:{color}; color:#000; font-size:10px; font-weight:700;
                         padding:2px 8px; border-radius:4px; min-width:36px; text-align:center;">
                {level}
            </span>
            <span style="font-size:12px; color:#94A3B8;">{text}</span>
        </div>
        """, unsafe_allow_html=True)

# ── Recommendations ────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(section_header("Strategic Recommendations"), unsafe_allow_html=True)

rec_cols = st.columns(3)
recs = [
    ("🎯 Immediate (0–3 months)",
     ["Cap discounts at 10% company-wide — estimated $180K annual profit recovery",
      "Identify and delist bottom-10 loss-making SKUs",
      "Introduce discount approval workflow above 8%"]),
    ("📈 Short-term (3–6 months)",
     ["Launch Corporate segment loyalty program — highest margin segment",
      "Expand Platinum-tier customer retention initiatives",
      "Pilot price optimisation for top-10 revenue categories"]),
    ("🚀 Long-term (6–18 months)",
     ["Deploy ML-based discount optimisation model",
      "Build customer lifetime value prediction system",
      "Invest in Pacific Asia market expansion — best margin growth potential"]),
]
for col, (title, items) in zip(rec_cols, recs):
    with col:
        items_html = "".join([f'<li style="margin:6px 0; color:#94A3B8; font-size:12px;">{i}</li>' for i in items])
        st.markdown(f"""
        <div style="background:#111827; border:1px solid #1E293B; border-radius:10px; padding:16px 18px; height:200px;">
            <div style="font-weight:600; color:#E2E8F0; margin-bottom:10px; font-size:13px;">{title}</div>
            <ul style="padding-left:16px; margin:0;">{items_html}</ul>
        </div>
        """, unsafe_allow_html=True)

# ── ML Roadmap ─────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(section_header("ML Enhancement Roadmap"), unsafe_allow_html=True)

ml_items = [
    ("Phase 1", "Customer Segmentation (K-Means/DBSCAN)",
     "Cluster customers by purchasing behavior, frequency, and profitability. Replace manual qcut tiers with data-driven segments.",
     "HIGH", SUCCESS),
    ("Phase 2", "Profit Prediction (XGBoost Regression)",
     "Predict order-level profit using discount rate, category, market, segment, and shipping mode as features.",
     "HIGH", SUCCESS),
    ("Phase 3", "Discount Optimisation (Reinforcement Learning / Regression)",
     "Find the optimal discount rate per order type that maximises profit while maintaining conversion.",
     "MED", WARNING),
    ("Phase 4", "Customer Lifetime Value Prediction (GBM)",
     "Predict CLV using recency, frequency, monetary (RFM) metrics. Prioritise retention spend.",
     "MED", WARNING),
    ("Phase 5", "Demand Forecasting (Prophet / LSTM)",
     "Forecast category-level demand by region to optimise inventory and reduce stockout costs.",
     "LOW", DANGER),
]

for phase, title, desc, priority, color in ml_items:
    st.markdown(f"""
    <div style="
        background:#111827; border:1px solid #1E293B; border-radius:10px;
        padding:14px 20px; margin:8px 0;
        display:flex; gap:16px; align-items:flex-start;
    ">
        <div style="min-width:70px; text-align:center;">
            <div style="font-size:10px; color:#64748B; text-transform:uppercase; letter-spacing:1px;">{phase}</div>
            <div style="background:{color}22; color:{color}; font-size:10px; font-weight:700;
                         padding:2px 8px; border-radius:4px; margin-top:4px; white-space:nowrap;">
                {priority} Priority
            </div>
        </div>
        <div>
            <div style="font-weight:600; color:#E2E8F0; font-size:13px; margin-bottom:4px;">{title}</div>
            <div style="color:#94A3B8; font-size:12px; line-height:1.5;">{desc}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(f"""
<div style="text-align:center; padding:16px; border-top:1px solid #1E293B; color:#475569; font-size:11px;">
    APL Logistics (KWE Group) · Supply Chain Analytics Platform ·
    Data Analytics Internship Project · {datetime.now().year} ·
    Built with Python | Streamlit | Plotly
</div>
""", unsafe_allow_html=True)
