# ML Models Directory

Trained model artifacts are stored here after running the ML scripts with `--save`.

| File | Description | Script |
|------|-------------|--------|
| `profit_model.pkl` | XGBoost / Ridge profit prediction model | `ml/profit_prediction.py --save` |
| `segmentation_model.pkl` | K-Means customer segmentation model + scaler | `ml/customer_segmentation.py --save` |

## Loading a saved model

```python
import pickle

with open("ml/models/profit_model.pkl", "rb") as f:
    bundle = pickle.load(f)

model    = bundle["model"]
le_dict  = bundle["le_dict"]
r2       = bundle["r2"]
mae      = bundle["mae"]

print(f"Model R²: {r2:.4f}  |  MAE: ${mae:.2f}")
```

## Regenerating models

```bash
# Profit prediction
python ml/profit_prediction.py --save

# Customer segmentation
python ml/customer_segmentation.py --save --n_clusters 4
```
