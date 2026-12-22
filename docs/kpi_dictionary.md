# ZippTo Night Owl Analytics — KPI Dictionary

All KPIs below are defined for **cleaned data** (exact duplicates removed, test orders excluded, city names standardized, timestamps normalized to IST).  
Per project guidelines, **GMV**, **Net Revenue**, and **Contribution Profit** are strictly separated.

---

## Financial Distinctions (Core Rule)

- **GMV (Gross Merchandise Value):** Total retail value of goods ordered before discounts and delivery fees. *Not ZippTo's revenue.*
- **Net Revenue:** ZippTo's earned take-rate plus delivery fee: `0.22 * (GMV - Discount) + Delivery Fee`.
- **Contribution Profit:** Net Revenue minus direct variable and attributable night-store operating costs: `Net Revenue - Rider Cost - Packaging Cost - Night Store Operating Cost`.

---

## KPI Definitions

| # | KPI | Definition | Exact Formula | Required Source Columns | Status | Business Interpretation |
|---:|---|---|---|---|---|---|
| 1 | **Total Orders** | Count of cleaned, successfully delivered orders. | `COUNT(DISTINCT order_id)` where `status = 'DELIVERED'` and `is_test = FALSE` | `orders.order_id`, `orders.status`, `orders.is_test` | Ready | Core measure of fulfilled customer demand. |
| 2 | **GMV (Gross Merchandise Value)** | Total gross value of goods across delivered orders (and **Net GMV** = GMV minus `REFUNDED` rows linked by `order_id`). | `SUM(gmv)` (for Net GMV: include negative `REFUNDED` `gmv` rows) | `orders.gmv`, `orders.status`, `orders.order_id` | Ready | Top-line marketplace scale; does not reflect ZippTo's retained margin. |
| 3 | **Net Revenue** | ZippTo's gross margin earned on discounted goods plus delivery fee income. | `SUM(0.22 * (gmv - discount) + delivery_fee)` | `orders.gmv`, `orders.discount`, `orders.delivery_fee`, `cost_sheet.gross_margin_on_goods` | Ready | True top-line revenue available to cover operating costs. |
| 4 | **Delivery Fee Revenue** | Total delivery fees collected from customers. | `SUM(delivery_fee)` | `orders.delivery_fee`, `orders.status` | Ready | Direct fee recovery; drops to ₹0 for `free_delivery` treatment orders. |
| 5 | **Rider Cost** | Total per-order payout to delivery riders based on IST order hour. | `SUM(rider_cost_per_order)` joined on `HOUR(created_at_ist) = hour` | `orders.created_at`, `orders.source_system`, `cost_rider_by_hour.hour`, `cost_rider_by_hour.rider_cost_per_order` | Ready | Largest variable fulfilment cost; significantly higher during 00:00–04:00 IST. |
| 6 | **Packaging Cost** | Variable packaging expense across delivered orders. | `Total Orders * 7.0` | `orders.order_id`, `cost_sheet.packaging_cost_per_order` | Ready | Linear variable cost per fulfilled order. |
| 7 | **Store Operating Cost** | **Night Store Cost:** Fixed ₹2,300 per `night_enabled` store per night since launch (`2026-09-28`). **Daytime Store Cost:** Not available in source files. | Night: `NightEnabledStoreNights * 2300.0` (including zero-order nights). Day: *Pending* | `stores.store_id`, `stores.night_enabled`, `cost_sheet.night_store_cost_per_store_per_night_inr` | Night: Ready / Day: **Pending** | Captures fixed overnight dark-store burn; omitting zero-order nights would understate cost. |
| 8 | **Contribution Profit** | Profit remaining after variable fulfilment costs and attributable night store fixed costs. | `Net Revenue - Rider Cost - Packaging Cost - Night Store Operating Cost` *(daytime excludes unprovided fixed store rent)* | Derived from KPIs 3, 5, 6, 7 | Ready (with Day fixed-cost scope note) | Primary CFO decision metric for economic viability. |
| 9 | **Contribution Profit per Order** | Unit economics profitability per delivered order. | `Contribution Profit / Total Orders` | Derived from KPIs 1 & 8 | Ready | Shows whether each additional order creates or destroys value. |
| 10 | **Average Order Value (AOV)** | Average gross basket size per delivered order. | `SUM(gmv) / Total Orders` (on `DELIVERED` orders) | `orders.gmv`, `orders.order_id`, `orders.status` | Ready | Higher AOV helps absorb fixed ₹58 night rider + store costs. |
| 11 | **Active Customers** | Unique customers placing at least one delivered order in the period. | `COUNT(DISTINCT customer_id)` where `status = 'DELIVERED'` | `orders.customer_id`, `orders.status` | Ready | Measures active user reach. |
| 12 | **Repeat Customer Rate** | Share of active customers placing 2 or more delivered orders (and **Night Repeat Rate** for ≥ 2 night orders since launch). | `(Customers with >= 2 delivered orders / Active Customers) * 100` | `orders.customer_id`, `orders.order_id`, `orders.created_at` | Ready | Indicator of habit formation and retention. |
| 13 | **Night Order Percentage** | Share of delivered orders since launch (`2026-09-28 00:00 IST`) placed between 00:00 and 04:00 IST. | `(Night Delivered Orders / Total Delivered Orders Since Launch) * 100` | `orders.created_at`, `orders.source_system`, `orders.status` | Ready | Measures demand adoption of the Night Owl window. |
| 14 | **Average Delivery Duration** | Mean actual delivery time in minutes for delivered orders. | `AVG(delivered_minutes)` where `status = 'DELIVERED'` | `orders.delivered_minutes`, `orders.status` | Ready | Operational speed benchmark (paired with on-time %: `delivered_minutes <= promised_minutes`). |
