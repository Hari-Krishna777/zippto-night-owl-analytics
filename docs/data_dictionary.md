# ZippTo Night Owl Analytics — Business Data Dictionary

All schemas, data types, null counts, and ranges below are verified directly against the raw source files.

---

## 1. `orders.csv` (340,249 rows × 15 columns)

Transactional order events across the 16-week analysis window (starting 3 August 2026).

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition & Cleaning Notes |
|---|---|---:|---:|---|---|
| `order_id` | `str` | 0 (0.0%) | 336,547 | `O0070731`, `O0281663` | Order identifier. Not unique in raw data due to exact duplicates and `REFUNDED` negative rows sharing the original `order_id`. |
| `customer_id` | `str` | 0 (0.0%) | 40,403 | `C035633`, `C000552` | Foreign key to `customers.customer_id`. Contains `C_TEST_QA` for test orders. |
| `store_id` | `str` | 0 (0.0%) | 28 | `SGUR06`, `SMUM04` | Foreign key to `stores.store_id`. |
| `rider_id` | `str` | 0 (0.0%) | 240 | `RGUR039`, `RMUM037` | Foreign key to `riders.rider_id`. |
| `city` | `str` | 0 (0.0%) | 13 | `Gurugram`, `mumbai`, `bengaluru ` | City name at order level. Contains casing/whitespace inconsistencies requiring standardization. |
| `created_at` | `str` | 0 (0.0%) | 333,070 | `2026-08-24T13:17:47Z`, `2026-11-10 18:02:19` | Order creation timestamp. Mixes UTC (`Z`) and IST timestamps depending on `source_system`. Must be normalized to IST. |
| `source_system` | `str` | 0 (0.0%) | 2 | `legacy_pos`, `app` | Originating order system; explains timestamp format/timezone differences. |
| `status` | `str` | 0 (0.0%) | 3 | `DELIVERED`, `REFUNDED`, `CANCELLED` | Order lifecycle status. |
| `gmv` | `float64` | 0 (0.0%) | 105,242 | Min: `-3166.67`, Max: `4088.40` | Gross Merchandise Value (INR). Positive for orders, negative for `REFUNDED` rows. |
| `discount` | `float64` | 0 (0.0%) | 5,120 | Min: `0.00`, Max: `75.00` | Promotional discount applied (INR). |
| `delivery_fee` | `float64` | 0 (0.0%) | 3 | `0.0`, `15.0`, `25.0` | Delivery fee charged to customer (INR). |
| `promo_code` | `str` | 280,899 (82.56%) | 2 | `SAVE15`, `NIGHT15` | Promo code applied (`NaN` when no promo code used). |
| `promised_minutes` | `int64` | 0 (0.0%) | 2 | `10`, `15` | Promised delivery SLA in minutes. |
| `delivered_minutes` | `float64` | 18,921 (5.56%) | 24 | Min: `4.0`, Max: `27.0` | Actual delivery duration in minutes (`NaN` for non-delivered rows). |
| `is_test` | `bool` | 0 (0.0%) | 2 | `False`, `True` | Flag indicating internal QA/test orders to exclude from analysis. |

---

## 2. `customers.csv` (42,000 rows × 3 columns)

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition |
|---|---|---:|---:|---|---|
| `customer_id` | `str` | 0 (0.0%) | 42,000 | `C000000`, `C000001` | Primary key. Unique customer identifier. |
| `city` | `str` | 0 (0.0%) | 4 | `Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad` | Customer's home city. |
| `signup_date` | `str` | 0 (0.0%) | 400 | `2026-04-28`, `2025-09-30` | Customer account registration date (`YYYY-MM-DD`). |

---

## 3. `stores.csv` (28 rows × 3 columns)

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition |
|---|---|---:|---:|---|---|
| `store_id` | `str` | 0 (0.0%) | 28 | `SBEN00`, `SBEN01` | Primary key. Dark store identifier. |
| `city` | `str` | 0 (0.0%) | 4 | `Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad` | Store operating city. |
| `night_enabled` | `bool` | 0 (0.0%) | 2 | `True`, `False` | Indicates whether the store operates during the 00:00–04:00 IST night window (incurs fixed ₹2,300/night cost since launch). |

---

## 4. `riders.csv` (240 rows × 2 columns)

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition |
|---|---|---:|---:|---|---|
| `rider_id` | `str` | 0 (0.0%) | 240 | `RBEN000`, `RBEN001` | Primary key. Delivery rider identifier. |
| `city` | `str` | 0 (0.0%) | 4 | `Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad` | Rider's operating city. |

---

## 5. `cost_rider_by_hour.csv` (24 rows × 2 columns)

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition |
|---|---|---:|---:|---|---|
| `hour` | `int64` | 0 (0.0%) | 24 | `0` to `23` | Primary key. Hour of day (0–23 IST). |
| `rider_cost_per_order` | `float64` | 0 (0.0%) | 3 | `34.0`, `42.0`, `58.0` | Rider payout per delivered order in INR for that hour. |

---

## 6. `experiment_assignment.csv` (42,000 rows × 3 columns)

| Column | Dtype | Nulls (%) | Unique | Min / Max or Samples | Business Definition |
|---|---|---:|---:|---|---|
| `customer_id` | `str` | 0 (0.0%) | 42,000 | `C000000`, `C000001` | Primary key & foreign key to `customers.customer_id`. |
| `experiment_group` | `str` | 0 (0.0%) | 2 | `control`, `free_delivery` | Experiment arm for the night free-delivery test. |
| `assigned_at` | `str` | 0 (0.0%) | 1 | `2026-09-28` | Assignment date (aligned with night delivery launch date). |

---

## 7. `cost_sheet.json` (4 keys)

| Key | Value | Business Definition |
|---|---|---|
| `gross_margin_on_goods` | `0.22` | 22% gross margin applied to `(gmv - discount)`. |
| `packaging_cost_per_order` | `7.0` | Packaging cost of ₹7.00 per order. |
| `night_store_cost_per_store_per_night_inr` | `2300.0` | Fixed operating cost of ₹2,300.00 per `night_enabled` store per night (00:00–04:00 IST) since launch, allocated across that store-night's orders (including zero-order nights in total cost). |
| `notes` | Text | Formula guidance: `Net revenue = 22% of (GMV - discount) + delivery fee`. |


---

## 8. Engineered Analytical Tables & Features (Day 2)

### `orders_features.csv` (335,647 rows × 46 columns)
Includes all cleaned `orders` columns plus:
- **Joined Dimension Attributes:** `customer_city`, `signup_date`, `store_city`, `night_enabled`, `rider_city`, `experiment_group`, `assigned_at`, `rider_cost_per_order`.
- **Temporal Features:** `created_at_ist`, `order_date`, `order_hour`, `day_of_week`, `month`, `is_weekend`, `is_night`, `is_since_launch`, `order_week`, `time_of_day_category`.
- **Financial & Operational Features:** `net_goods_value`, `net_revenue`, `packaging_cost`, `rider_cost`, `delivery_duration`, `delivery_delay_minutes`, `is_on_time`, `delivery_performance_category`, `order_status_category`.
- **Customer Features:** `customer_tenure_days`, `customer_delivered_order_count`, `is_repeat_customer`, `customer_activity_category`.

### `store_night_calendar.csv` (912 rows × 14 columns)
Composite PK: `(store_id, night_date)`. Covers all 16 `night_enabled` stores across 57 nights (`2026-09-28` to `2026-11-23`), including 16 zero-order nights.

| Column | Dtype | Definition |
|---|---|---|
| `store_id`, `city`, `night_enabled` | `str`, `str`, `bool` | Night-enabled store metadata. |
| `night_date` | `date` | Operating night date (`YYYY-MM-DD`). |
| `night_delivered_orders` | `int` | Delivered night orders (`0` on zero-order nights). |
| `night_gmv`, `night_discount`, `night_delivery_fee` | `float` | Aggregated night order financials (`0.0` on zero-order nights). |
| `night_net_revenue`, `night_rider_cost`, `night_packaging_cost` | `float` | Aggregated night revenue and variable costs (`0.0` on zero-order nights). |
| `night_store_cost` | `float` | Fixed ₹2,300.00 per night-enabled store per night. |
| `is_zero_order_night` | `bool` | `True` when `night_delivered_orders == 0`. |
| `night_contribution_profit` | `float` | `night_net_revenue - night_rider_cost - night_packaging_cost - night_store_cost`. |
