"""
Page 8 – Late Delivery Risk (Random Forest Classifier)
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

st.set_page_config(page_title="Late Delivery Risk | APL", page_icon="🚚", layout="wide")
st.markdown(KPI_CSS, unsafe_allow_html=True)

df_raw = load_data()

st.markdown("""
<h1 style="font-size:24px; font-weight:700; color:#E2E8F0;">
    🚚 Late Delivery Risk
</h1>
<p style="color:#64748B; font-size:13px;">
    Random Forest Classifier · Risk Probability · Confusion Matrix
</p>
<hr style="border-color:#1E293B; margin-bottom:20px;">
""", unsafe_allow_html=True)

# ── Train Model ──────────────────────────────────────────────────────────────
@st.cache_resource
def train_delivery_model(df):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import confusion_matrix, classification_report
    from sklearn.preprocessing import LabelEncoder

    cat_cols = [c for c in ["Shipping Mode", "Market", "Order Region"] if c in df.columns]
    num_cols = [c for c in ["Quantity", "Discount_Rate"] if c in df.columns]
    all_cols = cat_cols + num_cols

    sub = df[all_cols + ["Late_Risk"]].dropna().copy()

    encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        sub[col] = le.fit_transform(sub[col].astype(str))
        encoders[col] = le

    X = sub[all_cols].values
    y = sub["Late_Risk"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)

    return {
        "model": model,
        "features": all_cols,
        "cat_cols": cat_cols,
        "encoders": encoders,
        "cm": cm,
        "report": report,
        "importances": model.feature_importances_,
        "accuracy": report["accuracy"],
    }

with st.spinner("Training delivery risk classifier..."):
    result = train_delivery_model(df_raw)

model    = result["model"]
features = result["features"]
encoders = result["encoders"]

# ── Model Metrics ────────────────────────────────────────────────────────────
st.markdown(section_header("Model Performance"), unsafe_allow_html=True)
rep = result["report"]
c1, c2, c3, c4 = st.columns(4)
metrics = [
    (c1, "Accuracy",  f"{result['accuracy']*100:.1f}%",                     "Overall",  True),
    (c2, "Precision", f"{rep.get('1',{}).get('precision',0)*100:.1f}%",      "Class 1",  True),
    (c3, "Recall",    f"{rep.get('1',{}).get('recall',0)*100:.1f}%",         "Class 1",  True),
    (c4, "F1 Score",  f"{rep.get('1',{}).get('f1-score',0)*100:.1f}%",       "Class 1",  True),
]
for col, label, val, delta, pos in metrics:
    with col:
        st.markdown(kpi_card(label, val, delta, pos), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Risk Prediction Form ──────────────────────────────────────────────────────
st.markdown(section_header("Predict Delivery Risk"), unsafe_allow_html=True)
col_form, col_gauge = st.columns([1, 1])

with col_form:
    ship_options = df_raw["Shipping Mode"].dropna().unique().tolist() if "Shipping Mode" in df_raw else ["Standard Class"]
    market_options = df_raw["Market"].dropna().unique().tolist() if "Market" in df_raw else ["USCA"]
    region_options = df_raw["Order Region"].dropna().unique().tolist() if "Order Region" in df_raw else []

    sel_ship   = st.selectbox("Shipping Mode",  ship_options)   if "Shipping Mode"  in features else None
    sel_market = st.selectbox("Market",         market_options) if "Market"         in features else None
    sel_region = st.selectbox("Order Region",   region_options) if "Order Region"   in features and region_options else None
    sel_qty    = st.number_input("Order Quantity", min_value=1, max_value=100, value=3, step=1)
    sel_disc   = st.number_input("Discount Rate (0.0–0.5)", min_value=0.0, max_value=0.5, value=0.05, step=0.01)

    predict_btn = st.button("🚚 Predict Risk", use_container_width=True)

with col_gauge:
    if predict_btn:
        row = {}
        for feat in features:
            if feat == "Shipping Mode"  and sel_ship:
                row[feat] = encoders["Shipping Mode"].transform([sel_ship])[0]
            elif feat == "Market"       and sel_market:
                row[feat] = encoders["Market"].transform([sel_market])[0]
            elif feat == "Order Region" and sel_region:
                row[feat] = encoders["Order Region"].transform([sel_region])[0]
            elif feat == "Quantity":
                row[feat] = sel_qty
            elif feat == "Discount_Rate":
                row[feat] = sel_disc
            else:
                row[feat] = 0

        X_in  = np.array([[row[f] for f in features]])
        prob  = model.predict_proba(X_in)[0][1]
        label = "HIGH RISK 🔴" if prob > 0.6 else ("MEDIUM RISK 🟡" if prob > 0.35 else "LOW RISK 🟢")
        color = DANGER if prob > 0.6 else (WARNING if prob > 0.35 else SUCCESS)

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=prob * 100,
            number={"suffix": "%", "font": {"color": color, "size": 36}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#94A3B8"},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 35],  "color": "rgba(16,185,129,0.2)"},
                    {"range": [35, 60], "color": "rgba(245,158,11,0.2)"},
                    {"range": [60, 100],"color": "rgba(239,68,68,0.2)"},
                ],
                "threshold": {"line": {"color": color, "width": 4}, "value": prob * 100},
            },
            title={"text": label, "font": {"color": color, "size": 14}},
        ))
        apply_style(fig_gauge)
        fig_gauge.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_gauge, use_container_width=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:80px 20px; color:#64748B;">
            <div style="font-size:40px;">🚚</div>
            <div style="margin-top:10px;">Fill the form and click Predict Risk</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Confusion Matrix + Feature Importance ────────────────────────────────────
col_cm, col_fi = st.columns(2)

with col_cm:
    st.markdown(section_header("Confusion Matrix"), unsafe_allow_html=True)
    cm = result["cm"]
    labels_cm = ["On Time", "Late"]
    fig_cm = px.imshow(
        cm, text_auto=True,
        x=labels_cm, y=labels_cm,
        color_continuous_scale=["#0A0E1A", PRIMARY],
        labels={"x": "Predicted", "y": "Actual"},
    )
    apply_style(fig_cm)
    fig_cm.update_layout(height=300)
    st.plotly_chart(fig_cm, use_container_width=True)

with col_fi:
    st.markdown(section_header("Feature Importance"), unsafe_allow_html=True)
    fi_df = pd.DataFrame({
        "Feature": features,
        "Importance": result["importances"],
    }).sort_values("Importance", ascending=True)
    fig_fi = px.bar(
        fi_df, x="Importance", y="Feature", orientation="h",
        color="Importance",
        color_continuous_scale=["#1E293B", DANGER],
    )
    apply_style(fig_fi)
    fig_fi.update_layout(height=300, coloraxis_showscale=False)
    st.plotly_chart(fig_fi, use_container_width=True)

# ── Insights ─────────────────────────────────────────────────────────────────
st.markdown(section_header("Risk Insights"), unsafe_allow_html=True)
top_feat = features[np.argmax(result["importances"])]
acc = result["accuracy"]
st.markdown(insight_box(
    f"Model accuracy is <strong>{acc*100:.1f}%</strong>. "
    f"<strong>{top_feat}</strong> is the strongest predictor of late delivery risk."
), unsafe_allow_html=True)
st.markdown(insight_box(
    "Orders with high discount rates and large quantities from distant regions show "
    "significantly higher late delivery probability — review fulfillment SLAs for these orders."
), unsafe_allow_html=True)
