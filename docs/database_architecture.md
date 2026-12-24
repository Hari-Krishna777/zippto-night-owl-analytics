# ZippTo Night Owl Analytics — PostgreSQL Database Architecture

**Engine:** PostgreSQL 16 (`postgres:16-alpine` via Docker container `zippto-night-owl-db`, port `127.0.0.1:5432`)  
**Database Name:** `zippto_night_owl`  
**Schema Script:** [`sql/01_database_schema.sql`](../sql/01_database_schema.sql)

---

## 1. Entity-Relationship Design

The database separates dimension tables, order-grain fact records, and store-night fixed-cost calendar records to prevent row multiplication and double-counting of ₹2,300/night fixed store costs.

| Table | Grain | Primary Key | Foreign Keys |
|---|---|---|---|
| `customers` | 1 row per customer | `customer_id` | — |
| `stores` | 1 row per dark store | `store_id` | — |
| `riders` | 1 row per rider | `rider_id` | — |
| `rider_hourly_cost` | 1 row per IST hour (`0`–`23`) | `hour` | — |
| `experiment_assignment` | 1 row per assigned customer | `customer_id` | `customer_id → customers(customer_id)` |
| `orders` | 1 row per unique cleaned order | `order_id` | `customer_id → customers`, `store_id → stores`, `rider_id → riders`, `order_hour → rider_hourly_cost` |
| `store_night_calendar` | 1 row per `night_enabled` store × night since `2026-09-28` | `(store_id, night_date)` | `store_id → stores(store_id)` |

---

## 2. Indexing Strategy

Indexes are created on foreign keys (`customer_id`, `store_id`, `rider_id`, `order_hour`), temporal/geographic slicers (`order_date`, `city`, `night_date`), and the composite analytical slice `(status, is_since_launch, is_night)` used across all 12 business questions and Power BI views.
