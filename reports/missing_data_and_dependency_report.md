# ZippTo Night Owl Analytics — Missing-Data & Dependency Report (Day 1)

**Date:** 22 December 2026

## 1. File-Level Dependency Check

All 7 datasets referenced in the project specification are present locally:
- `data/raw_data/orders.csv` (340,249 rows × 15 cols)
- `data/raw_data/customers.csv` (42,000 rows × 3 cols)
- `data/raw_data/stores.csv` (28 rows × 3 cols)
- `data/raw_data/riders.csv` (240 rows × 2 cols)
- `data/raw_data/cost_rider_by_hour.csv` (24 rows × 2 cols)
- `data/raw_data/experiment_assignment.csv` (42,000 rows × 3 cols)
- `cost_sheet.json` (4 cost/margin parameters)

No source file is missing. Note that `experiment_assignment.csv` is spelled without the double `s` from the prompt (`experiment_assingment.csv`).

---

## 2. Missing Values Within Available Datasets

| Dataset | Column | Missing Count | Missing % | Root Cause / Day 2 Handling |
|---|---|---:|---:|---|
| `orders.csv` | `promo_code` | 280,899 | 82.56% | Expected: orders placed without a promotional code. Keep as `NULL` / `"NONE"` when modeling. |
| `orders.csv` | `delivered_minutes` | 18,921 | 5.56% | Expected for non-delivered (`CANCELLED` / `REFUNDED`) rows; verify in EDA that `DELIVERED` rows have 0 nulls. |
| All other tables/columns | — | 0 | 0.00% | Complete. |

---

## 3. Unavailable Fields / External Dependencies (Pending)

| Analytical Need | Missing Information | Impact on KPIs / Analysis | Mitigation |
|---|---|---|---|
| **Daytime Store Fixed Cost** | Daily rent/staffing cost for non-night hours | Daytime Contribution Profit excludes fixed store overhead; cannot compare full-store P&L directly without noting scope. | Explicitly label Daytime Contribution Profit as variable-cost contribution; apply ₹2,300/store-night strictly to `night_enabled` stores during 00:00–04:00 IST. |
| **SKU / Category Margins** | Item-level basket & category COGS | Assumes uniform 22% gross margin on `(gmv - discount)`. | Document as a core assumption; test margin sensitivity on Day 4. |
| **Marketing / CAC Spend** | Acquisition & promo campaign overhead | Promo discounts (`discount`) are tracked, but external marketing spend is unobserved. | Keep CAC out of order-level unit economics and note in CFO limitations. |
