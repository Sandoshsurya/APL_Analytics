"""
APL Logistics — ML Model Persistence & Loading
===============================================
Saves trained models once. Loads from disk on every dashboard launch.
No retraining overhead. Dashboard load: <2 seconds instead of ~45 seconds.

Usage:
    # In a training script — run once:
    from model_store import save_models
    save_models(segmentation_model, scaler, profit_model, delivery_model, encoders)

    # In the dashboard — run every time:
    from model_store import load_models
    models = load_models()

Author: Sandosh Surya
"""

import os
import joblib
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
ML_DIR    = Path(__file__).parent
SAVED_DIR = ML_DIR / "saved_models"
SAVED_DIR.mkdir(exist_ok=True)

MODEL_PATHS = {
    # Customer Segmentation
    "kmeans_model":      SAVED_DIR / "kmeans_model.pkl",
    "kmeans_scaler":     SAVED_DIR / "kmeans_scaler.pkl",
    "kmeans_features":   SAVED_DIR / "kmeans_features.pkl",

    # Profit Prediction
    "profit_model":      SAVED_DIR / "profit_model.pkl",
    "profit_scaler":     SAVED_DIR / "profit_scaler.pkl",
    "profit_encoders":   SAVED_DIR / "profit_encoders.pkl",
    "profit_features":   SAVED_DIR / "profit_features.pkl",

    # Late Delivery Risk
    "delivery_model":    SAVED_DIR / "delivery_model.pkl",
    "delivery_scaler":   SAVED_DIR / "delivery_scaler.pkl",
    "delivery_encoders": SAVED_DIR / "delivery_encoders.pkl",
    "delivery_features": SAVED_DIR / "delivery_features.pkl",
}


# ── Save ──────────────────────────────────────────────────────────────────────
def save_object(obj: Any, key: str) -> None:
    """Save a single object to the saved_models directory."""
    path = MODEL_PATHS[key]
    joblib.dump(obj, path)
    size_kb = path.stat().st_size / 1024
    logger.info(f"Saved {key} → {path.name} ({size_kb:.1f} KB)")
    print(f"  ✅ Saved: {path.name} ({size_kb:.1f} KB)")


def save_segmentation_artifacts(kmeans_model, scaler, features: list) -> None:
    """Save K-Means clustering model and its preprocessing artifacts."""
    print("\n💾 Saving Customer Segmentation artifacts...")
    save_object(kmeans_model, "kmeans_model")
    save_object(scaler,       "kmeans_scaler")
    save_object(features,     "kmeans_features")
    print("  ✅ Segmentation artifacts saved.\n")


def save_profit_artifacts(model, scaler, encoders: dict, features: list) -> None:
    """Save profit prediction model and preprocessing artifacts."""
    print("\n💾 Saving Profit Prediction artifacts...")
    save_object(model,    "profit_model")
    save_object(scaler,   "profit_scaler")
    save_object(encoders, "profit_encoders")
    save_object(features, "profit_features")
    print("  ✅ Profit prediction artifacts saved.\n")


def save_delivery_artifacts(model, scaler, encoders: dict, features: list) -> None:
    """Save delivery risk model and preprocessing artifacts."""
    print("\n💾 Saving Late Delivery Risk artifacts...")
    save_object(model,    "delivery_model")
    save_object(scaler,   "delivery_scaler")
    save_object(encoders, "delivery_encoders")
    save_object(features, "delivery_features")
    print("  ✅ Delivery risk artifacts saved.\n")


# ── Load ──────────────────────────────────────────────────────────────────────
def load_object(key: str) -> Optional[Any]:
    """
    Load a single saved object. Returns None if not found.
    Never raises — caller handles missing models gracefully.
    """
    path = MODEL_PATHS[key]
    if not path.exists():
        logger.warning(f"Model not found: {path}. Run the corresponding training script.")
        return None
    try:
        obj = joblib.load(path)
        logger.debug(f"Loaded {key} from {path.name}")
        return obj
    except Exception as e:
        logger.error(f"Failed to load {key}: {e}")
        return None


def load_segmentation_artifacts() -> Dict[str, Any]:
    """
    Load K-Means segmentation model and artifacts.
    Returns dict with keys: model, scaler, features (or None values if missing).
    """
    return {
        "model":    load_object("kmeans_model"),
        "scaler":   load_object("kmeans_scaler"),
        "features": load_object("kmeans_features"),
    }


def load_profit_artifacts() -> Dict[str, Any]:
    """
    Load profit prediction model and artifacts.
    Returns dict with keys: model, scaler, encoders, features.
    """
    return {
        "model":    load_object("profit_model"),
        "scaler":   load_object("profit_scaler"),
        "encoders": load_object("profit_encoders"),
        "features": load_object("profit_features"),
    }


def load_delivery_artifacts() -> Dict[str, Any]:
    """
    Load late delivery risk model and artifacts.
    Returns dict with keys: model, scaler, encoders, features.
    """
    return {
        "model":    load_object("delivery_model"),
        "scaler":   load_object("delivery_scaler"),
        "encoders": load_object("delivery_encoders"),
        "features": load_object("delivery_features"),
    }


def load_all_models() -> Dict[str, Dict[str, Any]]:
    """
    Load all three ML model groups in one call.
    Returns a nested dict suitable for passing to dashboard pages.

    Usage in dashboard:
        models = load_all_models()
        seg  = models["segmentation"]
        prof = models["profit"]
        del_ = models["delivery"]
    """
    print("📦 Loading ML models from saved_models/...")
    all_models = {
        "segmentation": load_segmentation_artifacts(),
        "profit":       load_profit_artifacts(),
        "delivery":     load_delivery_artifacts(),
    }
    loaded = sum(1 for g in all_models.values() for v in g.values() if v is not None)
    total  = sum(len(g) for g in all_models.values())
    print(f"✅ Loaded {loaded}/{total} model artifacts.\n")
    return all_models


# ── Validation ────────────────────────────────────────────────────────────────
def models_exist() -> bool:
    """
    Quick check: returns True only if ALL required model files are present.
    Use this in the dashboard to decide whether to show a 'models not trained' warning.
    """
    return all(path.exists() for path in MODEL_PATHS.values())


def list_saved_models() -> None:
    """Print a summary of all saved model files and their sizes."""
    print(f"\n📁 Saved models directory: {SAVED_DIR}\n")
    total_size = 0
    for key, path in MODEL_PATHS.items():
        if path.exists():
            size_kb = path.stat().st_size / 1024
            total_size += size_kb
            print(f"  ✅ {key:<25} → {path.name:<40} {size_kb:>8.1f} KB")
        else:
            print(f"  ❌ {key:<25} → NOT FOUND (run training script)")
    print(f"\n  Total: {total_size:.1f} KB ({total_size/1024:.2f} MB)\n")


# ── Dashboard Integration Pattern ──────────────────────────────────────────────
"""
HOW TO USE IN STREAMLIT DASHBOARD
===================================

In any ML dashboard page (e.g. 6_Customer_Segmentation.py):

    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'ml'))
    from model_store import load_segmentation_artifacts, models_exist

    @st.cache_resource
    def get_segmentation_model():
        return load_segmentation_artifacts()

    artifacts = get_segmentation_model()

    if artifacts["model"] is None:
        st.warning("⚠️ Segmentation model not trained. Run: python ml/train_customer_segmentation.py")
        st.stop()

    model   = artifacts["model"]
    scaler  = artifacts["scaler"]
    features = artifacts["features"]

    # Now use model.predict(), etc.

WHY @st.cache_resource?
========================
- cache_data = caches data (DataFrames, arrays) — serialised per hash
- cache_resource = caches global resources (ML models, DB connections) — single instance in memory
- For loaded joblib models, cache_resource is correct: loads once, held in memory for all users.
"""


if __name__ == "__main__":
    list_saved_models()
