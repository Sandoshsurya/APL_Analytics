"""
Train Late Delivery Risk – Random Forest Classifier
Run once: python ml/train_delivery_model.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

from dashboard.src.data_loader import load_data_raw
from ml.preprocessing import prepare_delivery_features

SAVE_PATH = os.path.join(os.path.dirname(__file__), "saved_models", "delivery_model.pkl")


def train():
    df = load_data_raw()
    X, y, feature_names, encoders = prepare_delivery_features(df)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)
    print(classification_report(y_test, y_pred))

    artifact = {
        "model": model,
        "features": feature_names,
        "encoders": encoders,
        "confusion_matrix": cm,
        "X_test": X_test,
        "y_test": y_test,
        "y_pred": y_pred,
    }

    joblib.dump(artifact, SAVE_PATH)
    print(f"✅ Delivery risk model saved → {SAVE_PATH}")


if __name__ == "__main__":
    train()
