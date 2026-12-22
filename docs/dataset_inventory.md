# ZippTo Night Owl Analytics — Dataset Inventory & Dependency Report

**Inspection Date:** 22 December 2026  
**Source Script:** [`src/data/inspect_datasets.py`](../src/data/inspect_datasets.py)

---

## 1. Dataset Availability & Dependency Status

All **7 required source files** from the project brief are present locally. No required source dataset is missing.

| # | Dataset | Local Path | Size | Rows | Columns | Exact Duplicate Rows | Primary-Key Candidate | Status |
|---|---|---|---:|---:|---:|---:|---|---|
| 1 | Orders | `data/raw_data/orders.csv` | 36.92 MB | 340,249 | 15 | 1,133 | None (composite/after cleaning; `order_id` repeats for duplicates & refunds) | Available |
| 2 | Customers | `data/raw_data/customers.csv` | 1.17 MB | 42,000 | 3 | 0 | `customer_id` | Available |
| 3 | Stores | `data/raw_data/stores.csv` | 628 B | 28 | 3 | 0 | `store_id` | Available |
| 4 | Riders | `data/raw_data/riders.csv` | 4.09 KB | 240 | 2 | 0 | `rider_id` | Available |
| 5 | Hourly Rider Cost | `data/raw_data/cost_rider_by_hour.csv` | 208 B | 24 | 2 | 0 | `hour` | Available |
| 6 | Experiment Assignment | `data/raw_data/experiment_assignment.csv` | 1.26 MB | 42,000 | 3 | 0 | `customer_id` | Available |
| 7 | Cost Sheet | `cost_sheet.json` | 324 B | 4 keys | — | — | N/A (parameter JSON) | Available |

> **Filename Note:** The prompt referenced `experiment_assingment.csv`; the actual file on disk is spelled `experiment_assignment.csv`.

---

## 2. Referential Integrity & Relationships

| Child Key | Parent Key | Child Distinct | Parent Distinct | Unmatched Keys | Sample Unmatched | Notes |
|---|---|---:|---:|---:|---|---|
| `orders.customer_id` | `customers.customer_id` | 40,403 | 42,000 | 1 | `C_TEST_QA` | QA/test customer ID present in `orders.csv`; must be filtered out during cleaning. |
| `orders.store_id` | `stores.store_id` | 28 | 28 | 0 | — | 100% referential integrity. |
| `orders.rider_id` | `riders.rider_id` | 240 | 240 | 0 | — | 100% referential integrity. |
| `experiment_assignment.customer_id` | `customers.customer_id` | 42,000 | 42,000 | 0 | — | Exact 1-to-1 match across all 42,000 customers. |

Additional relational links (to be joined after timestamp normalization in Day 2):
- `orders` (IST `order_hour`) → `cost_rider_by_hour.hour`
- `orders` (`store_id`, IST `order_date`, `is_night`) → `store_night_calendar` (to be generated for all `night_enabled == True` stores from **28 Sep 2026** onward, including zero-order nights).

---

## 3. Initial Data Quality & Dependency Observations

1. **Duplicate rows in `orders.csv`:** 1,133 exact duplicate rows detected; `order_id` has 336,547 unique values across 340,249 rows (3,702 extra rows due to exact duplicates plus `REFUNDED` rows sharing `order_id`).
2. **Mixed timestamp formats & timezones:** `orders.created_at` mixes UTC ISO strings (e.g., `2026-08-24T13:17:47Z`) and local space-separated strings (e.g., `2026-11-10 18:02:19`), tied to `source_system` (`legacy_pos` vs `app`).
3. **Dirty city strings:** `orders.city` has 13 distinct raw values (e.g., `"mumbai"`, `"bengaluru "`, `"Bengaluru"`), whereas dimension tables (`customers`, `stores`, `riders`) have 4 clean values (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`).
4. **Test orders:** `orders.is_test` has `True` rows, and `customer_id == "C_TEST_QA"` appears in `orders.csv`.
5. **Missing values:** Only `orders.promo_code` (280,899 nulls / 82.56% — expected when no promo applied) and `orders.delivered_minutes` (18,921 nulls / 5.56% — expected for non-delivered statuses) contain nulls.
6. **External/unobserved data not in raw files:** Fixed store operating costs during daytime, customer acquisition cost (CAC), marketing spend for `NIGHT15`/`SAVE15`, and item-level basket composition are not present in the provided datasets.
