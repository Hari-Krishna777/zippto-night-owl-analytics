# ZippTo Night Owl Analytics — Day 2 Data Quality Report

**Date:** 23 December 2026  
**Validation Status:** **18 / 18 automated checks PASSED** (`reports/validation_results.json`)

---

## 1. Cleaning Summary by Dataset

| Dataset | Raw Rows | Final Rows | Exact Duplicates Removed | Cross-System Duplicates Removed | Test Rows Removed | Nulls Remaining |
|---|---:|---:|---:|---:|---:|---:|
| `orders.csv` | 340,249 | 335,647 | 2,155 | 1,547 | 900 | 18,666 (`delivered_minutes` on non-delivered rows only) |
| `customers.csv` | 42,000 | 42,000 | 0 | 0 | 0 | 0 |
| `stores.csv` | 28 | 28 | 0 | 0 | 0 | 0 |
| `riders.csv` | 240 | 240 | 0 | 0 | 0 | 0 |
| `cost_rider_by_hour.csv` | 24 | 24 | 0 | 0 | 0 | 0 |
| `experiment_assignment.csv` | 42,000 | 42,000 | 0 | 0 | 0 | 0 |

### Key Cleaning Findings & Justified Actions
1. **Timestamp Normalization (`orders.created_at` → `created_at_ist`):**
   - `102,224` raw rows were stamped in UTC (`Z` suffix from `legacy_pos`), while `238,025` rows were stamped in IST (`app`). All timestamps were converted to timezone-aware `Asia/Kolkata` (`IST`) before deduplication and hour extraction.
2. **Deduplication (`3,702` total duplicate rows removed):**
   - `2,155` exact duplicate rows and `1,547` cross-system / city-variant duplicates sharing the same `order_id` (e.g., identical order appearing once in `legacy_pos` UTC and once in `app` IST) were removed deterministically, yielding `336,547` unique `order_id`s.
3. **Test Orders Excluded (`900` unique orders):**
   - All rows with `is_test == True` or `customer_id == 'C_TEST_QA'` were removed, resolving the single unmatched foreign key in `orders.customer_id`.
4. **City Standardization:**
   - 13 raw `orders.city` variants (`Bengaluru`, `Bangalore`, `BLR`, `bengaluru `, `Mumbai`, `mumbai`, `Bombay`, `Gurugram`, `Gurgaon`, `gurugram`, `Hyderabad`, `hyderabad`, `Hyd`) were mapped to 4 canonical cities.
5. **Status & Missingness Retention:**
   - `orders_clean.csv` retains `DELIVERED` (`316,981`), `REFUNDED` (`10,005`), and `CANCELLED` (`8,661`) rows so both delivered KPIs and refund/net-GMV calculations remain accurate.
   - `promo_code` nulls (`277,075` after cleaning) were filled with `'NONE'`.
   - `delivered_minutes` nulls (`18,666`) occur exclusively on `REFUNDED` and `CANCELLED` rows (`0` nulls on `DELIVERED` rows).

---

## 2. Dataset Integration & Store-Night Calendar Verification

- **Order-Level Integration (`data/analytical/orders_integrated.csv`):**
  - Left-joined `orders_clean` (`335,647` rows) with `customers_clean`, `stores_clean`, `riders_clean`, `experiment_assignment_clean`, and `cost_rider_by_hour_clean` using validated `many-to-one` (`m:1`) joins.
  - Row count remained **335,647** after every join with **0 unmatched keys**.
- **Store-Night Calendar (`data/analytical/store_night_calendar.csv`):**
  - Built across all **16 `night_enabled == True` stores** × **57 nights** (`2026-09-28` through `2026-11-23`) = **912 store-nights**.
  - Verified **16 zero-order store-nights**, retaining ₹2,300/night fixed store cost on every night (total fixed night store cost = **₹2,097,600**).
  - Reconciled 100% of night delivered orders between `orders_features.csv` and `store_night_calendar.csv`, with `0` night orders placed on `night_enabled == False` stores.
