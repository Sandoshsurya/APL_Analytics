# ML Integration Setup Guide

## New Files Added

### ML Pages (dashboard/pages/)
- `6_Customer_Segmentation.py` – KMeans clustering, 4 segments
- `7_Profit_Prediction.py` – Random Forest Regressor
- `8_Late_Delivery_Risk.py` – Random Forest Classifier  
- `9_AI_Insights.py` – Auto-generated executive insights

### ML Training Scripts (ml/)
- `preprocessing.py` – Shared feature preparation
- `train_customer_segmentation.py` – Train & save KMeans
- `train_profit_model.py` – Train & save RF Regressor
- `train_delivery_model.py` – Train & save RF Classifier

## Setup Steps

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the dashboard (ML trains automatically on first load)
cd dashboard
streamlit run app.py
```

## Notes
- ML models train **automatically inside the dashboard** using @st.cache_resource
- No need to run training scripts separately (they are optional for pre-training)
- All 4 new pages appear in sidebar under "ML & AI" section
