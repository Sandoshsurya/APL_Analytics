# 📦 APL Logistics — Supply Chain Analytics Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.20+-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.4+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![License](https://img.shields.io/badge/License-Internal-blue?style=for-the-badge)

**An end-to-end Business Intelligence & Machine Learning platform for supply chain profitability analysis**

*Data Analytics Internship Project · APL Logistics (KWE Group)*

[📊 View Dashboard](#how-to-run) · [📋 Reports](reports/) · [🤖 ML Models](ml/) · [📁 Project Structure](#project-structure)

</div>

---

## 🎯 Project Overview

This project delivers a **corporate-grade, interactive Business Intelligence platform** analysing supply chain performance across customers, products, markets, and discount strategies for APL Logistics (KWE Group).

The platform simulates the end-to-end workflow of a real-world Data Analyst — from raw data ingestion and cleaning through to executive-level insights, machine learning models, and AI-powered strategic recommendations.

**Key capabilities:**
- 9-page interactive Streamlit dashboard with real-time filtering
- 3 production-ready ML models (Customer Segmentation, Profit Prediction, Late Delivery Risk)
- AI Insights engine powered by Claude AI
- Executive reports, visual exports, and automated recommendations

---

## 🚨 Business Problem

APL Logistics operates across 5 global markets with 180,000+ annual orders. Despite $36.78M in revenue, the company faces:

| Problem | Impact |
|---------|--------|
| Profit margin at **10.78%** | Below logistics industry average of ~15% |
| **24% of orders** generate a loss | $872K+ in value leakage annually |
| Aggressive discounting above **15%** | Consistent loss territory per order |
| Top 10 products = **42% of profit** | High concentration risk |
| No ML-powered predictive capability | Reactive, not proactive decision-making |

**Goal:** Transform raw order data into actionable intelligence that enables data-driven decisions across sales, operations, and leadership.

---

## 📊 Key Results

| KPI | Value | Assessment |
|-----|-------|------------|
| Total Revenue Analysed | **$36.78M** | Strong |
| Total Profit | **$3.97M** | Needs improvement |
| Profit Margin | **10.78%** | Below industry avg (~15%) |
| Unique Customers | **~21,000+** | Healthy base |
| Markets Covered | **5 Global Markets** | USCA, Europe, LATAM, Asia, Africa |
| Orders Analysed | **180,000+** | Full operational picture |
| Avg Discount Rate | **~10.2%** | Primary risk factor |
| Profitable Orders | **~76%** | 24% loss-making |

---

## 🗃️ Dataset Description

| Attribute | Detail |
|-----------|--------|
| Source | APL Logistics (KWE Group) internal order data |
| Records | 180,000+ order transactions |
| Features | 40+ columns (customers, products, geography, shipping, financials) |
| Time Period | Multi-year historical data |
| Markets | USCA, Europe, LATAM, Pacific Asia, Africa |
| Countries | 164 countries |
| Segments | Consumer, Corporate, Home Office |

Key columns: `Order Id`, `Customer Id`, `Customer Segment`, `Market`, `Region`, `Country`, `Product Name`, `Category`, `Sales`, `Profit`, `Discount Rate`, `Shipping Mode`, `Order Status`, `Late Delivery Risk`

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    APL LOGISTICS ANALYTICS PLATFORM              │
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌────────────────────┐ │
│  │  Raw Data    │───▶│  ETL Layer   │───▶│  Analytics Engine  │ │
│  │  CSV 180K+   │    │  Pandas /    │    │  Plotly Charts     │ │
│  │  orders      │    │  NumPy clean │    │  KPI Calculations  │ │
│  └──────────────┘    └──────────────┘    └────────────────────┘ │
│                                                    │             │
│                       ┌────────────────────────────▼──────────┐ │
│                       │         Streamlit Dashboard (9 pages)  │ │
│                       │  Overview · Customer · Product ·       │ │
│                       │  Market · Discount · Executive ·       │ │
│                       │  Segmentation · Prediction · AI        │ │
│                       └────────────────────────────────────────┘ │
│                                                    │             │
│         ┌──────────────────────────────────────────▼──────────┐  │
│         │                   ML Engine                          │  │
│         │  ┌────────────┐  ┌──────────────┐  ┌─────────────┐ │  │
│         │  │  K-Means   │  │  Random      │  │  Random     │ │  │
│         │  │  Customer  │  │  Forest      │  │  Forest     │ │  │
│         │  │  Segment.  │  │  Profit Pred │  │  Delivery   │ │  │
│         │  └────────────┘  └──────────────┘  └─────────────┘ │  │
│         │           Saved via joblib (no retraining)           │  │
│         └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
APL_Analytics/
│
├── 📊 dashboard/                    # Streamlit Application
│   ├── app.py                       # Main entry — Executive Overview
│   ├── .streamlit/
│   │   └── config.toml              # Theme configuration
│   ├── pages/
│   │   ├── 1_Customer_Analytics.py  # Segment performance, tier heatmap
│   │   ├── 2_Product_Analytics.py   # Category profit, price-margin scatter
│   │   ├── 3_Market_Analytics.py    # World choropleth, region waterfall
│   │   ├── 4_Discount_Analytics.py  # Discount impact, optimal zones
│   │   ├── 5_Executive_Summary.py   # Full strategic report
│   │   ├── 6_Customer_Segmentation.py  # K-Means ML clustering
│   │   ├── 7_Profit_Prediction.py   # Random Forest regressor
│   │   ├── 8_Late_Delivery_Risk.py  # RF classifier, risk scoring
│   │   └── 9_AI_Insights.py         # Claude AI-powered analysis
│   └── src/
│       ├── data_loader.py           # Cached data loading + KPI functions
│       └── styles.py                # Professional dark theme + CSS
│
├── 🤖 ml/
│   ├── ml_models.py                 # ML core logic (all phases)
│   ├── customer_segmentation.py     # K-Means pipeline
│   ├── profit_prediction.py         # Random Forest regressor
│   ├── preprocessing.py             # Feature engineering utilities
│   ├── train_customer_segmentation.py  # Training script
│   ├── train_profit_model.py        # Training script
│   ├── train_delivery_model.py      # Training script
│   └── saved_models/                # Persisted models (joblib)
│
├── 📓 notebooks/
│   └── SupplyChain_EDA.ipynb        # Full exploratory data analysis
│
├── 📁 data/
│   └── APL_Logistics.csv            # Raw dataset (not in repo — see data/README.md)
│
├── 🖼️ visuals/                       # Static chart exports (PNG)
│   ├── top_products_profit.png
│   ├── customer_segment.png
│   ├── discount_impact.png
│   └── ... (10 chart exports)
│
├── 📋 reports/
│   ├── Executive_Summary.md         # Corporate executive report
│   ├── Research_Paper_Structure.md  # Academic paper outline
│   └── PowerPoint_Structure.md      # Slide content guide
│
├── 📁 outputs/
│   ├── exports/                     # CSV/Excel exports
│   ├── dashboards/                  # Dashboard screenshots
│   └── predictions/                 # ML output files
│
├── assets/                          # Logo, banner
├── requirements.txt
├── SETUP_ML.md                      # ML model training guide
└── README.md
```

---

## 🚀 How to Run

### Prerequisites
- Python 3.11+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/sandoshsurya/APL-Analytics.git
cd APL_Analytics
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add the dataset
Place `APL_Logistics.csv` in the `data/` folder. (See `data/README.md` for column reference.)

### 4. Train ML models (first time only)
```bash
cd ml
python train_customer_segmentation.py
python train_profit_model.py
python train_delivery_model.py
```
Models are saved to `ml/saved_models/` and loaded automatically thereafter.

### 5. Launch the dashboard
```bash
cd dashboard
streamlit run app.py
```

### 6. Open in browser
```
http://localhost:8501
```

---

## 📊 Dashboard Features

| Page | What You Get | Key Charts |
|------|-------------|------------|
| 🏠 **Executive Overview** | KPI cards, market-level revenue & margin | Grouped bar-line combo, Treemap, Sunburst |
| 👥 **Customer Analytics** | Segment performance, customer value tiers | Heatmap, Donut, Top-15 customer bar |
| 📦 **Product Analytics** | Category profitability, price-vs-margin | Treemap, Scatter plot, Category heatmap |
| 🌍 **Market Analytics** | Global geographic performance | World choropleth, Waterfall, Region bars |
| 💸 **Discount Analytics** | Discount impact on profit, loss threshold | Scatter + trendline, Profit zone chart |
| 📋 **Executive Summary** | Full strategic narrative & scorecard | KPI scorecard, Risk matrix |
| 🧠 **Customer Segmentation** | K-Means ML clusters, RFM analysis | Cluster scatter, Radar chart |
| 💰 **Profit Prediction** | Order-level profit prediction form | Feature importance bar, Actual vs Predicted |
| 🚚 **Late Delivery Risk** | Shipment risk scoring & prediction | Risk gauge, Confusion matrix |
| 🤖 **AI Insights** | Claude AI analysis of filtered data | Natural language recommendations |

All pages support **global filters** (Market, Segment, Order Status) applied from the sidebar.

---

## 🤖 Machine Learning Models

### Model 1 — Customer Segmentation (K-Means Clustering)
- **Input features:** Total Sales, Order Count, Avg Discount, Avg Order Value
- **Output:** 4 customer clusters (Champion, Loyal, At-Risk, Lost)
- **Business use:** Target retention spend, personalise marketing
- **Accuracy metric:** Silhouette Score

### Model 2 — Profit Prediction (Random Forest Regressor)
- **Input features:** Category, Market, Segment, Discount Rate, Quantity, Shipping Mode
- **Output:** Predicted profit per order (before order is placed)
- **Business use:** Pre-approve orders below profit threshold
- **Accuracy:** R² Score, MAE

### Model 3 — Late Delivery Risk (Random Forest Classifier)
- **Input features:** Shipping mode, order region, product category, order priority
- **Output:** Delivery risk probability (0–100%) + classification
- **Business use:** Proactively flag at-risk shipments
- **Accuracy:** Accuracy, F1 Score, Confusion Matrix

All models are **persisted via joblib** and loaded from `ml/saved_models/` — no retraining on dashboard launch.

---

## 🖼️ Screenshots

| Section | Screenshot |
|---------|-----------|
| Executive Overview | `outputs/dashboards/01_executive_overview.png` |
| Customer Analytics | `outputs/dashboards/02_customer_analytics.png` |
| Market Choropleth | `outputs/dashboards/03_market_choropleth.png` |
| ML Segmentation | `outputs/dashboards/04_customer_segmentation.png` |
| Profit Prediction | `outputs/dashboards/05_profit_prediction.png` |
| AI Insights | `outputs/dashboards/06_ai_insights.png` |

*(Run the dashboard and capture screenshots to populate this folder)*

---

## 📈 Key Business Insights

1. **Discount policy is the #1 profit leakage mechanism.** Orders above 15% discount are consistently loss-making. Capping discounts at 10% recovers an estimated $180K+ annually.

2. **Consumer segment drives revenue; Corporate drives margin.** Investment should be split: volume growth in Consumer, margin maximisation in Corporate.

3. **USCA + Europe = 65% of global revenue.** Pacific Asia has the best margin growth trajectory and is underinvested.

4. **Top 10 products = 42% of total profit** — concentration risk. Diversification required.

5. **Platinum customers (top 25%) generate 58% of revenue.** A structured Platinum Retention Program has the highest ROI of any initiative.

6. **24% of orders are loss-making.** Pre-order profit prediction (ML Model 2) can intercept these before confirmation.

---

## 💡 Business Recommendations

### Immediate (0–3 Months)
- Cap all discounts at 10% maximum — estimated $180K annual recovery
- Delist 10 lowest-margin products
- Launch Corporate segment margin optimisation

### Short-term (3–6 Months)
- Deploy Platinum Customer loyalty retention program
- Pilot dynamic pricing for top-10 revenue categories
- Implement discount approval workflow for orders >8%

### Long-term (6–18 Months)
- Expand Pacific Asia operations (best margin growth trajectory)
- Build CLV prediction system (Phase 4 ML)
- Deploy demand forecasting (Phase 5 ML)

---

## 🔮 Future Scope

- [ ] **Phase 4 ML** — Customer Lifetime Value (CLV) prediction using gradient boosting
- [ ] **Phase 5 ML** — Demand forecasting with Prophet / LSTM
- [ ] **Real-time data pipeline** — Connect to live ERP/CRM feeds via API
- [ ] **Automated reporting** — Scheduled email PDF reports to executives
- [ ] **Mobile dashboard** — Responsive PWA version for field teams
- [ ] **Multi-user access** — Role-based dashboard views (Sales, Ops, Finance)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Dashboard | Streamlit 1.35+ |
| Visualisation | Plotly 5.20+ |
| Data Processing | Pandas 2.1+, NumPy 1.26+ |
| Machine Learning | Scikit-learn 1.4+, XGBoost 2.0+ |
| Model Persistence | joblib 1.3+ |
| Reporting | openpyxl, Matplotlib, Seaborn |
| AI Insights | Anthropic Claude API |

---

## 👨‍💻 Author

**Sandosh Surya**
Data Analytics Intern · APL Logistics (KWE Group)
Tamil Nadu, India

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/sandoshsurya)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=flat&logo=github)](https://github.com/sandoshsurya)

---

## 📄 License

Internal project for internship evaluation and portfolio purposes.
Dataset belongs to APL Logistics (KWE Group). Not for commercial redistribution.

---

<div align="center">
<sub>Built with ❤️ using Python · Streamlit · Plotly · Scikit-learn · Claude AI</sub>
</div>
