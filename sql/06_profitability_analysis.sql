-- ZippTo Night Owl Analytics — Module 3D: Profitability Analysis (Questions 10–11)
-- Cost assumptions (cost_sheet.json):
--   Net Revenue = 0.22 * (GMV - Discount) + Delivery Fee
--   Packaging Cost = INR 7.00 per DELIVERED order
--   Night Store Fixed Cost = INR 2,300.00 per night_enabled store per night since launch
--   (Daytime fixed store rent is not provided in source data)

-- ============================================================================
-- QUESTION 10: What is the contribution performance of midnight delivery?
-- ============================================================================
WITH night_orders_agg AS (
    SELECT
        COUNT(*) AS delivered_orders,
        ROUND(SUM(gmv), 2) AS gmv,
        ROUND(SUM(discount), 2) AS discount,
        ROUND(SUM(0.22 * (gmv - discount)), 2) AS gross_margin_contribution,
        ROUND(SUM(delivery_fee), 2) AS delivery_fee_revenue,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND is_night
),
night_fixed AS (
    SELECT ROUND(SUM(night_store_cost), 2) AS store_operating_cost
    FROM store_night_calendar
)
SELECT
    o.delivered_orders,
    o.gmv,
    o.discount,
    o.gross_margin_contribution,
    o.delivery_fee_revenue,
    o.net_revenue,
    o.rider_cost,
    o.packaging_cost,
    f.store_operating_cost,
    ROUND(o.net_revenue - o.rider_cost - o.packaging_cost - f.store_operating_cost, 2) AS contribution_profit,
    ROUND((o.net_revenue - o.rider_cost - o.packaging_cost - f.store_operating_cost) / NULLIF(o.delivered_orders, 0), 2) AS contribution_profit_per_order,
    ROUND((o.net_revenue - o.rider_cost - o.packaging_cost) / NULLIF(o.delivered_orders, 0), 2) AS variable_contribution_per_order
FROM night_orders_agg o
CROSS JOIN night_fixed f;

-- Night vs Day Contribution Profit Comparison (Since Launch)
WITH night_part AS (
    SELECT
        'Night (00:00-04:00)' AS day_part,
        COUNT(*) AS delivered_orders,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost,
        (SELECT ROUND(SUM(night_store_cost), 2) FROM store_night_calendar) AS night_store_cost
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND is_night
),
day_part AS (
    SELECT
        'Day (04:00-24:00)' AS day_part,
        COUNT(*) AS delivered_orders,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost,
        0.00::NUMERIC AS night_store_cost
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND NOT is_night
)
SELECT
    day_part,
    delivered_orders,
    net_revenue,
    rider_cost,
    packaging_cost,
    night_store_cost,
    ROUND(net_revenue - rider_cost - packaging_cost - night_store_cost, 2) AS contribution_profit,
    ROUND((net_revenue - rider_cost - packaging_cost - night_store_cost) / NULLIF(delivered_orders, 0), 2) AS contribution_per_order
FROM (SELECT * FROM night_part UNION ALL SELECT * FROM day_part) t;

-- ============================================================================
-- QUESTION 11: Which stores, cities, and hours are profitable?
-- ============================================================================
-- 11A. Night Contribution Profit by Store (from verified store_night_calendar)
SELECT
    store_id,
    city,
    SUM(night_delivered_orders) AS midnight_orders,
    ROUND(SUM(night_net_revenue), 2) AS net_revenue,
    ROUND(SUM(night_rider_cost), 2) AS rider_cost,
    ROUND(SUM(night_packaging_cost), 2) AS packaging_cost,
    ROUND(SUM(night_store_cost), 2) AS fixed_store_cost,
    ROUND(SUM(night_contribution_profit), 2) AS contribution_profit,
    ROUND(SUM(night_contribution_profit) / NULLIF(SUM(night_delivered_orders), 0), 2) AS contribution_per_order
FROM store_night_calendar
GROUP BY store_id, city
ORDER BY contribution_profit DESC;

-- 11B. Night Contribution Profit by City (answers Q7 in questions.md as well)
SELECT
    city,
    SUM(night_delivered_orders) AS midnight_orders,
    ROUND(SUM(night_net_revenue), 2) AS net_revenue,
    ROUND(SUM(night_store_cost), 2) AS fixed_store_cost,
    ROUND(SUM(night_contribution_profit), 2) AS contribution_profit,
    ROUND(SUM(night_contribution_profit) / NULLIF(SUM(night_delivered_orders), 0), 2) AS contribution_per_order
FROM store_night_calendar
GROUP BY city
ORDER BY contribution_per_order ASC;

-- 11C. Hourly Profitability Since Launch
-- Night hours (0-3) allocate fixed night store cost proportionally to night orders in that hour
WITH hourly_orders AS (
    SELECT
        order_hour,
        is_night,
        COUNT(*) AS delivered_orders,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch
    GROUP BY order_hour, is_night
),
total_night_cost AS (
    SELECT
        SUM(night_store_cost) AS total_fixed_cost,
        NULLIF(SUM(night_delivered_orders), 0) AS total_night_orders
    FROM store_night_calendar
)
SELECT
    h.order_hour,
    CASE WHEN h.is_night THEN 'Night' ELSE 'Day' END AS day_part,
    h.delivered_orders,
    h.net_revenue,
    h.rider_cost,
    h.packaging_cost,
    CASE
        WHEN h.is_night THEN ROUND(t.total_fixed_cost * h.delivered_orders / t.total_night_orders, 2)
        ELSE 0.00
    END AS allocated_night_store_cost,
    ROUND(
        h.net_revenue - h.rider_cost - h.packaging_cost -
        CASE WHEN h.is_night THEN t.total_fixed_cost * h.delivered_orders / t.total_night_orders ELSE 0.00 END,
        2
    ) AS contribution_profit,
    ROUND(
        (h.net_revenue - h.rider_cost - h.packaging_cost -
         CASE WHEN h.is_night THEN t.total_fixed_cost * h.delivered_orders / t.total_night_orders ELSE 0.00 END)
        / NULLIF(h.delivered_orders, 0),
        2
    ) AS contribution_per_order
FROM hourly_orders h
CROSS JOIN total_night_cost t
ORDER BY h.order_hour;
