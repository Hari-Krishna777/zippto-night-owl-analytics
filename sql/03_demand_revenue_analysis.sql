-- ZippTo Night Owl Analytics — Module 3A: Demand & Revenue Analysis (Questions 1–3)

-- ============================================================================
-- QUESTION 1: How much demand does midnight delivery generate?
-- ============================================================================
-- 1A. Overall & Since-Launch Midnight Order Volume & Share (DELIVERED orders)
SELECT
    'All 16 Weeks' AS window_scope,
    COUNT(*) AS total_delivered_orders,
    COUNT(*) FILTER (WHERE is_night) AS midnight_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_night) / NULLIF(COUNT(*), 0), 2) AS midnight_order_pct
FROM orders
WHERE status = 'DELIVERED'
UNION ALL
SELECT
    'Since Launch (>= 2026-09-28 IST)' AS window_scope,
    COUNT(*) AS total_delivered_orders,
    COUNT(*) FILTER (WHERE is_night) AS midnight_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_night) / NULLIF(COUNT(*), 0), 2) AS midnight_order_pct
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch;

-- 1B. Orders by Hour of Day (IST) Since Launch
SELECT
    order_hour,
    CASE WHEN is_night THEN 'Night (00-04)' ELSE 'Day (04-24)' END AS day_part,
    COUNT(*) AS delivered_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_orders_pct,
    ROUND(SUM(gmv), 2) AS total_gmv
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch
GROUP BY order_hour, is_night
ORDER BY order_hour;

-- 1C. Midnight Orders by Day of Week Since Launch
SELECT
    day_of_week,
    is_weekend,
    COUNT(*) AS midnight_orders,
    ROUND(SUM(gmv), 2) AS midnight_gmv,
    ROUND(AVG(gmv), 2) AS midnight_aov
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch AND is_night
GROUP BY day_of_week, is_weekend
ORDER BY midnight_orders DESC;

-- ============================================================================
-- QUESTION 2: How does midnight delivery compare with daytime delivery?
-- Comparable Window: Since Launch (>= 2026-09-28 00:00 IST)
-- ============================================================================
SELECT
    CASE WHEN is_night THEN 'Night (00:00-04:00)' ELSE 'Day (04:00-24:00)' END AS day_part,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(AVG(gmv), 2) AS aov,
    ROUND(SUM(discount), 2) AS total_discount,
    ROUND(SUM(delivery_fee), 2) AS delivery_fee_revenue,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(AVG(net_revenue), 2) AS net_revenue_per_order
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Net GMV (including REFUNDED negative rows) and Refund Rate Since Launch
SELECT
    CASE WHEN is_night THEN 'Night (00:00-04:00)' ELSE 'Day (04:00-24:00)' END AS day_part,
    ROUND(SUM(gmv) FILTER (WHERE status = 'DELIVERED'), 2) AS delivered_gmv,
    ROUND(ABS(SUM(gmv) FILTER (WHERE status = 'REFUNDED')), 2) AS refunded_gmv,
    ROUND(SUM(gmv) FILTER (WHERE status IN ('DELIVERED', 'REFUNDED')), 2) AS net_gmv,
    ROUND(
        100.0 * ABS(SUM(gmv) FILTER (WHERE status = 'REFUNDED'))
        / NULLIF(SUM(gmv) FILTER (WHERE status = 'DELIVERED'), 0),
        2
    ) AS refund_rate_pct
FROM orders
WHERE is_since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- ============================================================================
-- QUESTION 3: Which stores generate the highest midnight demand?
-- ============================================================================
WITH store_night_stats AS (
    SELECT
        o.store_id,
        o.city,
        COUNT(*) AS midnight_orders,
        ROUND(SUM(o.gmv), 2) AS midnight_gmv,
        ROUND(AVG(o.gmv), 2) AS midnight_aov,
        ROUND(SUM(o.net_revenue), 2) AS midnight_net_revenue
    FROM orders o
    WHERE o.status = 'DELIVERED' AND o.is_since_launch AND o.is_night
    GROUP BY o.store_id, o.city
)
SELECT
    RANK() OVER (ORDER BY midnight_orders DESC) AS demand_rank,
    store_id,
    city,
    midnight_orders,
    midnight_gmv,
    midnight_aov,
    midnight_net_revenue,
    ROUND(100.0 * midnight_orders / SUM(midnight_orders) OVER (), 2) AS midnight_order_share_pct
FROM store_night_stats
ORDER BY demand_rank;
