# ZippTo Night Owl Analytics — Integration & Transformation Guide

## 1. Analytical Table Architecture

To prevent unintended row multiplication or overstated fixed costs, Day 2 produces two distinct analytical tables in `data/analytical/`:

1. **`orders_features.csv` (`335,647` rows × `46` columns)** — Order-grain table (`PK: order_id`), enriched with customer, store, rider, experiment, hourly rider cost, and engineered features.
2. **`store_night_calendar.csv` (`912` rows × `14` columns)** — Store-night grain table (`PK: (store_id, night_date)`), covering every `night_enabled` store for every night since `2026-09-28`, including zero-order nights.

---

## 2. Verified Join Relationships (`orders_integrated.csv`)

| Left Table | Right Table | Join Type | Join Key | Cardinality | Unmatched Keys |
|---|---|---|---|---|---:|
| `orders_clean` | `customers_clean` | `LEFT` | `customer_id = customer_id` | `m:1` | 0 |
| `orders_clean` | `stores_clean` | `LEFT` | `store_id = store_id` | `m:1` | 0 |
| `orders_clean` | `riders_clean` | `LEFT` | `rider_id = rider_id` | `m:1` | 0 |
| `orders_clean` | `experiment_assignment_clean` | `LEFT` | `customer_id = customer_id` | `m:1` | 0 |
| `orders_clean` | `cost_rider_by_hour_clean` | `LEFT` | `order_hour = hour` | `m:1` | 0 |

---

## 3. Engineered Features & Formulas

### Temporal Features (IST)
- `order_date`: Calendar date of `created_at_ist`.
- `order_hour`: Hour of day (`0`–`23`) in IST.
- `day_of_week`, `month`, `is_weekend`: Derived from `created_at_ist` (`Saturday`/`Sunday` = `True`).
- `is_night`: `order_hour IN (0, 1, 2, 3)` (`00:00–04:00 IST`).
- `is_since_launch`: `created_at_ist >= '2026-09-28 00:00:00+05:30'`.
- `order_week`: `((created_at_ist - '2026-08-03 00:00:00+05:30').days // 7) + 1` (Weeks 1–16).
- `time_of_day_category`: `Night (00-04)`, `Morning (04-12)`, `Afternoon (12-17)`, `Evening (17-21)`, `Late Evening (21-24)`.

### Financial & Operational Features
- `net_goods_value`: `gmv - discount`
- `net_revenue`: `0.22 * (gmv - discount) + delivery_fee` for `DELIVERED` orders (`0.0` otherwise).
- `packaging_cost`: `7.0` for `DELIVERED` orders (`0.0` otherwise).
- `rider_cost`: `rider_cost_per_order` for `DELIVERED` orders (`0.0` otherwise).
- `delivery_duration`: `delivered_minutes`
- `delivery_delay_minutes`: `delivered_minutes - promised_minutes`
- `is_on_time`: `delivered_minutes <= promised_minutes` (on `DELIVERED` orders).
- `delivery_performance_category`: `On-Time`, `Delayed`, or `Not Delivered`.
- `order_status_category`: `Fulfilled`, `Refunded`, or `Cancelled`.

### Customer Features
- `customer_tenure_days`: `(order_date - signup_date)` in days.
- `customer_delivered_order_count`: Count of distinct `DELIVERED` orders per `customer_id`.
- `is_repeat_customer`: `customer_delivered_order_count >= 2`.
- `customer_activity_category`: `No Delivered Orders`, `One-Time`, `Repeat (2-5)`, or `Loyal (6+)`.
