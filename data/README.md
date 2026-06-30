# Dataset

Place the APL Logistics dataset here:

```
data/
└── APL_Logistics.csv    ← required (not included in repo — proprietary)
```

## Dataset Overview

| Attribute | Value |
|-----------|-------|
| Source | APL Logistics ERP System |
| Format | CSV (latin-1 encoding) |
| Records | ~180,519 orders |
| Columns | 40 features |
| Markets | 5 (USCA, Europe, LATAM, Pacific Asia, Africa) |
| Countries | 164 |
| Customers | ~21,000+ |

## Key Columns Used

| Column | Renamed To | Description |
|--------|-----------|-------------|
| `Benefit per order` | `Profit` | Per-order profit ($) |
| `Order Item Discount Rate` | `Discount_Rate` | Discount as decimal (0–0.25) |
| `Order Item Discount` | `Discount_Amount` | Absolute discount ($) |
| `Order Profit Per Order` | `Order_Profit` | Order-level profit |
| `Order Item Product Price` | `Item_Price` | Unit price |
| `Order Item Profit Ratio` | `Profit_Ratio` | Profit/Revenue ratio |
| `Order Item Quantity` | `Quantity` | Units ordered |
| `Sales` | `Sales` | Revenue ($) |
| `Market` | `Market` | Global market segment |
| `Customer Segment` | `Customer Segment` | Consumer / Corporate / Home Office |
| `Shipping Mode` | `Shipping Mode` | Standard / First / Second / Same Day |
| `Order Country` | `Order Country` | Country of order destination |

## Derived Columns (computed in `data_loader.py`)

| Column | Formula | Description |
|--------|---------|-------------|
| `Profit_Margin_Pct` | `Profit / Sales * 100` | Per-row margin % |
| `Is_Profitable` | `Profit > 0` | Boolean flag |
| `Discount_Bucket` | `pd.cut(Discount_Rate, bins=...)` | Discretised discount bands |
| `Customer_Tier` | `pd.qcut(Sales per customer, q=4)` | Bronze / Silver / Gold / Platinum |
