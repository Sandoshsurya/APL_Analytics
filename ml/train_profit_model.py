"""
Train Profit Prediction – Random Forest Regressor
Run once: python ml/train_profit_model.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

from dashboard.src.data_loader import load_data_raw
from ml.preprocessing import prepare_profit_features

SAVE_PATH = os.path.join(os.path.dirname(__file__), "saved_models", "profit_model.pkl")


def train():
    df = load_data_raw()
    X, y, feature_names = prepare_profit_features(df)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    r2  = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"R² = {r2:.4f}  |  MAE = ${mae:.2f}")

    artifact = {
        "model": model,
        "features": feature_names,
        "r2": r2,
        "mae": mae,
        "X_test": X_test,
        "y_test": y_test,
        "y_pred": y_pred,
    }

    joblib.dump(artifact, SAVE_PATH)
    print(f"✅ Profit model saved → {SAVE_PATH}")


if __name__ == "__main__":
    train()
