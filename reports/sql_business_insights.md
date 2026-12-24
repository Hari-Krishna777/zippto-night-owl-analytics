# ZippTo Night Owl Analytics — SQL Business Insights Report (Day 3)

**Database:** PostgreSQL 16 (`zippto_night_owl`)  
**Comparable Post-Launch Window:** `2026-09-28 00:00:00 IST` through `2026-11-23 05:03:47 IST`  
**Verified Query Output Log:** [`reports/sql_query_outputs.txt`](sql_query_outputs.txt)

> **Evidence Discipline:** Every metric below is taken directly from executed PostgreSQL queries. Observed facts are separated from analytical interpretations and recommendations (which will be stress-tested with statistical hypothesis tests and sensitivity modeling on Day 4).

---

## Executive Summary of SQL Findings

| Metric (Since Launch) | Night (00:00–04:00 IST) | Day (04:00–24:00 IST) |
|---|---:|---:|
| **Delivered Orders** | 29,343 (16.89% share) | 144,383 (83.11% share) |
| **Gross GMV** | ₹13,940,154.26 | ₹83,063,651.18 |
| **Average Order Value (AOV)** | ₹475.08 | ₹575.30 |
| **Net Revenue** | ₹3,336,581.57 (₹113.71/order) | ₹20,067,264.76 (₹138.99/order) |
| **Refund Rate (% of Delivered GMV)** | 3.71% | 1.66% |
| **On-Time Delivery %** | 80.31% (12.51 min avg) | 66.58% (9.12 min avg) |
| **Variable Contribution / Order** | +₹48.71 | +₹97.17 *(excl. day fixed rent)* |
| **Fixed Night Store Cost** | ₹2,097,600.00 (912 store-nights) | *Not provided* |
| **Total Contribution Profit** | **-₹668,313.43 (-₹22.78/order)** | **+₹14,030,313.76** *(variable only)* |

---

## A. Demand & Revenue Analysis (`sql/03_demand_revenue_analysis.sql`)

### Question 1: How much demand does midnight delivery generate?
- **Actual Result:** `29,343` delivered midnight orders (`16.89%` of `173,726` post-launch orders; `9.26%` of all `316,981` 16-week orders). Hourly volume peaks at **00:00–01:00 IST** (`12,281` orders, `7.07%` of all post-launch orders) and tapers sharply by **03:00–04:00 IST** (`2,963` orders, `1.71%`). Demand is steady across all 7 days (`4,076` Thursday to `4,308` Wednesday).
- **Interpretation & CFO Implication:** Midnight demand is concentrated in the first two hours (00:00–02:00 IST accounts for `71.8%` of night volume). Keeping stores open through 03:00–04:00 IST yields low incremental volume.

### Question 2: How does midnight delivery compare with daytime delivery?
- **Actual Result:** Night AOV (`₹475.08`) is `₹100.22` lower than Day AOV (`₹575.30`), and Night net revenue per order (`₹113.71`) is `₹25.28` lower than Day (`₹138.99`). Night refund rate (`3.71%`, `₹517,112.52` refunded GMV) is more than double Day (`1.66%`).
- **Interpretation & CFO Implication:** Smaller baskets + higher refund rates + `free_delivery` fee waivers compress per-order revenue right when fulfilment costs peak.

### Question 3: Which stores generate the highest midnight demand?
- **Actual Result:** All 4 Bengaluru stores rank #1–#4 (`SBEN01`: `2,588`, `SBEN00`: `2,517`, `SBEN02`: `2,494`, `SBEN03`: `2,471`), followed by all 4 Mumbai stores (`2,169`–`2,311`). Gurugram (`1,269`–`1,340`) and Hyderabad (`1,240`–`1,298`) generate roughly half the volume per store.
- **CFO Implication:** Demand is sharply bifurcated between Tier-1 high-density hubs (Bengaluru/Mumbai) and low-density markets (Gurugram/Hyderabad).

---

## B. Customer Behaviour Analysis (`sql/04_customer_analysis.sql`)

### Question 4: How many customers use midnight delivery?
- **Actual Result:** `8,968` unique midnight customers (`23.86%` of `37,580` active post-launch customers). `7,740` use both Day & Night, while `1,228` are Night-only.
- **CFO Implication:** Night delivery serves nearly a quarter of the active base, mostly existing daytime customers rather than pure new-user acquisition.

### Question 5: Are midnight customers repeat customers?
- **Actual Result:** **85.72%** (`7,687 / 8,968`) placed 2+ night orders since launch (`3.27` average night orders/customer; max `11`). `45.90%` placed 2–3 orders, `35.63%` placed 4–6, and `4.19%` placed 7+.
- **Limitation:** Observed over the 8-week post-launch window (`2026-09-28` to `2026-11-23`).

### Question 6: Which customers contribute the most midnight GMV?
- **Actual Result:** Repeat (`2–4` orders, `5,716` users) and VIP (`5+` orders, `1,971` users) customers generate **95.71%** of all midnight GMV (`56.94%` + `38.77%`), while single-order users contribute `4.29%`. Top 10 customers placed `7–11` orders (`₹5,410`–`₹6,811` GMV each; reported via anonymized `customer_id`).

---

## C. Operational Performance Analysis (`sql/05_operational_analysis.sql`)

### Question 7: How does delivery performance differ between midnight and daytime?
- **Actual Result:** Night average delivery duration is `12.51` mins (median `13.00`, `80.31%` on-time) vs. Day `9.12` mins (median `9.00`, `66.58%` on-time). However, Night cancellation rate is higher (`3.91%` vs. `2.42%` Day).
- **Interpretation:** Higher on-time % at night despite slower absolute times reflects a wider promised SLA at night (`15` min vs `10` min), while higher cancellations warrant operational review.

### Question 8: How does rider cost vary by hour?
- **Actual Result:** `cost_rider_by_hour` charges **₹58.00/order** for `00:00–03:59`, **₹42.00/order** for `22:00–23:59` and `04:00–05:59`, and **₹34.00/order** for `06:00–21:59`. Night rider cost totaled `₹1,701,894.00`.

### Question 9: Which stores have the highest operating burden?
- **Actual Result:** Across `912` store-nights (`16` stores × `57` nights), every store had `1` zero-order night (`16` total). Bengaluru averages `43.35–45.40` orders/night (`₹50.66–₹53.06` fixed store cost/order) and Mumbai `38.05–40.54` (`₹56.73–₹60.44`/order), whereas Hyderabad (`21.75–22.77`) and Gurugram (`22.26–23.51`) carry **`₹97.84–₹105.73` fixed store cost per order**.

---

## D. Profitability Analysis (`sql/06_profitability_analysis.sql`)

### Question 10: What is the contribution performance of midnight delivery?
- **Actual Result:** Night Gross GMV = `₹13,940,154.26`; Gross Margin (`22%` of `GMV - Discount`) = `₹2,996,856.57`; Delivery Fee Revenue = `₹339,725.00`; Net Revenue = `₹3,336,581.57`; Rider Cost = `₹1,701,894.00`; Packaging Cost = `₹205,401.00`; Fixed Night Store Cost = `₹2,097,600.00`.
- **Bottom Line:** Variable contribution is **+₹48.71/order** (`+₹1,429,286.57`), but after fixed store cost, Night Contribution Profit is **-₹668,313.43 (-₹22.78/order)**.
- **Limitation:** Daytime fixed store rent is not provided in `cost_sheet.json`, so Day contribution profit (`+₹97.17/order`) reflects variable contribution only.

### Question 11: Which stores and hours are profitable?
- **Actual Result:** All 16 stores and all 4 night hours (`0–3`) are negative after fixed store cost allocation, but **Bengaluru is near break-even** (`-₹27,015.72` total, **`-₹2.68/order`**; `SBEN01` is `-₹0.64/order`) and Mumbai is `-₹10.43/order` (`-₹93,621.58`). **Hyderabad (`-₹273,096.17`, `-₹53.96/order`) and Gurugram (`-₹274,579.95`, `-₹52.41/order`) generate 82.0% of total Night Owl losses.**

---

## E. Experiment Analysis (`sql/07_experiment_analysis.sql`)

### Question 12: What does the treatment-versus-control experiment tell us?
- **Actual Result (ITT across all 42,000 assigned users):**
  - `free_delivery` (`21,098` users): `15,754` night orders (`0.7467` orders/user, `88.11%` repeat rate, `₹355.09` GMV/user, `₹76.36` net revenue/user, **`₹27.82` variable contribution/user**).
  - `control` (`20,902` users): `13,589` night orders (`0.6501` orders/user, `83.26%` repeat rate, `₹308.51` GMV/user, `₹82.56` net revenue/user, **`₹40.30` variable contribution/user**).
- **Key Observation:** Free delivery drove a **+14.85% lift** in night orders per assigned user, **but reduced variable contribution per assigned user by ₹12.48** (`-31.0%`), because waived delivery fees (`₹15–₹25`) were not offset by higher basket margin.
- **Next Step (Day 4):** Run formal statistical significance tests (two-sample t-test / bootstrap CIs) and model whether removing `free_delivery` or discontinuing Hyderabad/Gurugram turns Night Owl profitable.
