"""
Page 7 – Profit Prediction (Random Forest Regressor)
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
                        apply_style, PRIMARY, SUCCESS, WARNING, DANGER)

st.set_page_config(page_title="Profit Prediction | APL", page_icon="💰", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

df_raw = load_data()

st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    💰 Profit Prediction
</h1>
<p style="color:#64748B; font-size:13px;">
    Random Forest Regressor · Feature Importance · Actual vs Predicted
</p>
<hr style="border-color:#1E293B; margin-bottom:20px;">
""", unsafe_allow_html=True)

# ── Train Model ──────────────────────────────────────────────────────────────
@st.cache_resource
def train_profit_model(df):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import r2_score, mean_absolute_error

    feature_cols = [c for c in ["Sales", "Discount_Rate", "Quantity", "Product Price"] if c in df.columns]
    sub = df[feature_cols + ["Profit"]].dropna()

    X = sub[feature_cols].values
    y = sub["Profit"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    return {
        "model": model,
        "features": feature_cols,
        "r2": r2_score(y_test, y_pred),
        "mae": mean_absolute_error(y_test, y_pred),
        "y_test": y_test[:500],
        "y_pred": y_pred[:500],
        "importances": model.feature_importances_,
    }

with st.spinner("Training Random Forest model..."):
    result = train_profit_model(df_raw)

model     = result["model"]
features  = result["features"]
r2        = result["r2"]
mae       = result["mae"]

# ── Model Metrics ────────────────────────────────────────────────────────────
st.markdown(section_header("Model Performance"), unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
metrics = [
    (c1, "R² Score",       f"{r2:.4f}",    "Model Accuracy",     True),
    (c2, "MAE",            f"${mae:.2f}",  "Mean Abs Error",     r2 > 0.7),
    (c3, "Features Used",  str(len(features)), "Input Variables", True),
    (c4, "Trees",          "200",          "Random Forest Size", True),
]
for col, label, val, delta, pos in metrics:
    with col:
        st.markdown(kpi_card(label, val, delta, pos), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Prediction Form ───────────────────────────────────────────────────────────
st.markdown(section_header("Predict Profit"), unsafe_allow_html=True)
col_form, col_result = st.columns([1, 1])

with col_form:
    inputs = {}
    defaults = {
        "Sales": 500.0,
        "Discount_Rate": 0.05,
        "Quantity": 3,
        "Product Price": 150.0,
    }
    labels = {
        "Sales": "Sales Amount ($)",
        "Discount_Rate": "Discount Rate (0.0 – 0.5)",
        "Quantity": "Order Quantity",
        "Product Price": "Product Price ($)",
    }
    for feat in features:
        if feat == "Quantity":
            inputs[feat] = st.number_input(labels.get(feat, feat), min_value=1, max_value=100,
                                           value=int(defaults.get(feat, 1)), step=1)
        else:
            inputs[feat] = st.number_input(labels.get(feat, feat), value=float(defaults.get(feat, 0.0)),
                                           step=0.01 if "Rate" in feat else 10.0)

    predict_btn = st.button("🔮 Predict Profit", use_container_width=True)

with col_result:
    if predict_btn:
        X_input = np.array([[inputs[f] for f in features]])
        prediction = model.predict(X_input)[0]
        color = SUCCESS if prediction > 0 else DANGER
        label = "Profitable ✅" if prediction > 0 else "Loss ⚠️"
        st.markdown(f"""
        <div class="kpi-card" style="border-top: 4px solid {color}; margin-top:20px; padding:30px;">
            <div class="kpi-label">PREDICTED PROFIT</div>
            <div class="kpi-value" style="font-size:36px; color:{color};">${prediction:,.2f}</div>
            <div class="kpi-delta">{label}</div>
        </div>
        """, unsafe_allow_html=True)

        margin = (prediction / inputs["Sales"] * 100) if inputs["Sales"] > 0 else 0
        st.markdown(f"""
        <div class="insight-box" style="margin-top:16px;">
            Estimated <strong>Profit Margin: {margin:.1f}%</strong><br>
            Sales: ${inputs['Sales']:,.2f} → Predicted Profit: ${prediction:,.2f}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:60px 20px; color:#64748B;">
            <div style="font-size:40px;">🔮</div>
            <div style="margin-top:10px;">Fill in the form and click Predict</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Feature Importance + Actual vs Predicted ─────────────────────────────────
col_fi, col_av = st.columns(2)

with col_fi:
    st.markdown(section_header("Feature Importance"), unsafe_allow_html=True)
    fi_df = pd.DataFrame({
        "Feature": features,
        "Importance": result["importances"],
    }).sort_values("Importance", ascending=True)

    fig_fi = px.bar(
        fi_df, x="Importance", y="Feature", orientation="h",
        color="Importance",
        color_continuous_scale=["#1E293B", PRIMARY],
        labels={"Importance": "Importance Score"},
    )
    fig_fi.update_traces(text=fi_df["Importance"].map("{:.3f}".format), textposition="outside")
    apply_style(fig_fi)
    fig_fi.update_layout(height=300, showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_fi, use_container_width=True)

with col_av:
    st.markdown(section_header("Actual vs Predicted"), unsafe_allow_html=True)
    av_df = pd.DataFrame({"Actual": result["y_test"], "Predicted": result["y_pred"]})
    fig_av = px.scatter(
        av_df, x="Actual", y="Predicted",
        opacity=0.5, color_discrete_sequence=[PRIMARY],
        labels={"Actual": "Actual Profit ($)", "Predicted": "Predicted Profit ($)"},
    )
    # Perfect prediction line
    min_v = min(av_df["Actual"].min(), av_df["Predicted"].min())
    max_v = max(av_df["Actual"].max(), av_df["Predicted"].max())
    fig_av.add_shape(type="line", x0=min_v, y0=min_v, x1=max_v, y1=max_v,
                     line=dict(color=SUCCESS, width=2, dash="dash"))
    apply_style(fig_av)
    fig_av.update_layout(height=300)
    st.plotly_chart(fig_av, use_container_width=True)

# ── Insights ─────────────────────────────────────────────────────────────────
st.markdown(section_header("Model Insights"), unsafe_allow_html=True)
top_feat = features[np.argmax(result["importances"])]
st.markdown(insight_box(
    f"<strong>{top_feat}</strong> is the most important predictor of profit, "
    f"contributing {max(result['importances'])*100:.1f}% to the model's decisions."
), unsafe_allow_html=True)
st.markdown(insight_box(
    f"Model R² = <strong>{r2:.4f}</strong> — the model explains {r2*100:.1f}% of profit variance. "
    f"MAE of <strong>${mae:.2f}</strong> means predictions are within that range on average."
), unsafe_allow_html=True)
