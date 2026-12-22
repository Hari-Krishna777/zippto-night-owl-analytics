# ZippTo Night Owl Analytics — Business Problem Statement

**Prepared:** 22 December 2026  
**Project:** ZippTo Night Owl Analytics  
**Decision Owner:** Chief Financial Officer (CFO), ZippTo

---

## 1. Business Problem

ZippTo launched midnight grocery delivery (**"Night Owl"**, operating **12:00 AM – 4:00 AM IST**) in **Week 9 (28 September 2026, 00:00 IST)** across selected night-enabled dark stores in four cities (**Bengaluru, Mumbai, Gurugram, and Hyderabad**). While midnight delivery was introduced to capture late-night demand and increase asset utilization, operating dark stores overnight incurs a fixed **₹2,300 per night-enabled store per night** (even on zero-order nights) alongside higher overnight rider payouts (**₹58/order** vs. ₹34–₹42/order during daytime hours).

Leadership currently lacks an integrated, audited view of whether Night Owl orders generate positive unit economics, whether customer repeat behaviour justifies the fixed store overhead, and whether the **free-delivery experiment** (`free_delivery` vs. `control`) profitably drives incremental night demand.

---

## 2. Business Objective

Deliver an end-to-end, reproducible analytical evaluation (Python, PostgreSQL/SQL, Power BI) that enables ZippTo's CFO to decide whether midnight grocery delivery (00:00–04:00 IST) should be:

1. **Continued** as-is,
2. **Expanded** to additional stores or cities,
3. **Modified** (e.g., store selection, operating hours, delivery fee/promo structure), or
4. **Discontinued** entirely.

---

## 3. Key Stakeholders & CFO Decision Requirements

| Stakeholder | Primary Interest |
|---|---|
| **CFO (Primary Decision Maker)** | Contribution profit (after variable + fixed night store costs), cash burn by city/store, experiment ROI, and clear go/no-go/modify recommendation. |
| **Operations & Logistics** | Delivery SLA compliance (`delivered_minutes <= promised_minutes`), rider cost per hour, store-night utilization (including zero-order nights). |
| **Growth & Marketing** | Night order share, AOV, repeat customer rate, promo usage (`NIGHT15`, `SAVE15`), and free-delivery experiment lift. |
| **City / Store Managers** | Store-level and city-level performance disparities. |

### CFO Decision Requirements
The final recommendation must quantify:
- Net GMV, Net Revenue, and Contribution Profit (total and per-order) comparing **Night vs. Day** since launch.
- Impact of **zero-order store-nights** on true night unit economics.
- City-level and store-level outliers (especially negative-margin cities/stores).
- Causal impact and profitability of the `free_delivery` experiment.
- Sensitivity scenarios (Continue, Expand, Modify, Discontinue).

---

## 4. Scope, Operating Windows & Key Assumptions

- **Analysis Period:** 16 weeks starting **3 August 2026** (Weeks 1–8 pre-launch baseline; Weeks 9–16 post-launch).
- **Night Delivery Launch:** **28 September 2026, 00:00 IST**.
- **Midnight Operating Window:** **00:00 – 04:00 IST** (hours `0, 1, 2, 3`). All other hours (`4`–`23` IST) are classified as **Day**.
- **Cleaned Order Scope:** Delivered orders only (`status == 'DELIVERED'`), after removing exact duplicates, excluding `is_test == True` / `C_TEST_QA`, standardizing city spellings, and converting all timestamps to **IST** (`Asia/Kolkata`). Refunds are tracked via separate negative `REFUNDED` rows linked by `order_id`.
- **Financial Assumptions (`cost_sheet.json` & `cost_rider_by_hour.csv`):**
  - Gross margin on goods = **22%** of `(gmv - discount)`
  - Net revenue = `0.22 * (gmv - discount) + delivery_fee`
  - Packaging cost = **₹7.00 per order**
  - Night store fixed cost = **₹2,300.00 per `night_enabled` store per night** since launch, spread over that store-night's orders (and retained in total fixed cost even when a store-night has zero orders)
  - Rider cost = hourly per-order payout from `cost_rider_by_hour.csv` (`₹58` overnight vs. `₹34–₹42` daytime).

---

## 5. Data Limitations & Questions Requiring Additional Datasets

### Known Data Limitations
1. **No Daytime Store Fixed Cost:** `cost_sheet.json` specifies fixed store cost only for night-enabled stores during 00:00–04:00 IST. Daytime contribution profit therefore excludes fixed store rent/staffing overhead.
2. **No Item-Level / Category Margin Data:** A flat 22% gross margin is assumed across all orders rather than SKU-level margins.
3. **No Customer Acquisition Cost (CAC) or Marketing Spend:** Promo discounts (`discount`) are captured, but external ad spend or referral costs are not provided.
4. **Raw Data Hygiene Issues:** Mixed UTC/IST timestamps (`source_system`), 13 raw city spellings, 1,133 exact duplicate rows, and test orders (`is_test`, `C_TEST_QA`) must be cleaned before any KPI calculation.

### Questions Requiring Additional Datasets
- What are the **daytime fixed store operating costs** (rent, utilities, dark-store staff) for a full-P&L comparison?
- Which **product categories** (e.g., snacks, dairy, beverages) drive midnight baskets, and do their actual margins differ from 22%?
- What is **rider utilization / idle standby cost** during 00:00–04:00 IST beyond the per-order payout?
- Does midnight availability improve **long-term customer LTV / daytime retention** beyond the 16-week window?
