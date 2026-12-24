-- ZippTo Night Owl Analytics — Module 3B: Customer Behaviour Analysis (Questions 4–6)
-- Observation Period: Since Night Launch (>= 2026-09-28 00:00 IST)

-- ============================================================================
-- QUESTION 4: How many customers use midnight delivery?
-- ============================================================================
WITH cust_flags AS (
    SELECT
        customer_id,
        BOOL_OR(is_night) AS used_night,
        BOOL_OR(NOT is_night) AS used_day
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_active_customers_since_launch,
    COUNT(*) FILTER (WHERE used_night) AS unique_midnight_customers,
    COUNT(*) FILTER (WHERE used_day) AS unique_daytime_customers,
    COUNT(*) FILTER (WHERE used_night AND used_day) AS customers_using_both,
    COUNT(*) FILTER (WHERE used_night AND NOT used_day) AS midnight_only_customers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE used_night) / NULLIF(COUNT(*), 0), 2) AS midnight_customer_pct
FROM cust_flags;

-- ============================================================================
-- QUESTION 5: Are midnight customers repeat customers?
-- ============================================================================
WITH night_cust_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders,
        ROUND(SUM(gmv), 2) AS night_gmv
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND is_night
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS active_midnight_customers,
    COUNT(*) FILTER (WHERE night_orders = 1) AS one_time_midnight_customers,
    COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_midnight_customers,
    ROUND(100.0 * COUNT(*) FILTER (WHERE night_orders >= 2) / NULLIF(COUNT(*), 0), 2) AS night_repeat_rate_pct,
    ROUND(AVG(night_orders), 2) AS avg_night_orders_per_customer,
    MAX(night_orders) AS max_night_orders_by_customer
FROM night_cust_orders;

-- Frequency distribution of night orders per customer
WITH night_cust_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND is_night
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN night_orders = 1 THEN '1 order (First-time)'
        WHEN night_orders BETWEEN 2 AND 3 THEN '2-3 orders (Moderate Repeat)'
        WHEN night_orders BETWEEN 4 AND 6 THEN '4-6 orders (Frequent)'
        ELSE '7+ orders (Power Night Owl)'
    END AS frequency_bucket,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct
FROM night_cust_orders
GROUP BY 1
ORDER BY MIN(night_orders);

-- ============================================================================
-- QUESTION 6: Which customers contribute the most midnight GMV? (Anonymized IDs)
-- ============================================================================
WITH night_cust AS (
    SELECT
        o.customer_id,
        c.city,
        COUNT(*) AS midnight_orders,
        ROUND(SUM(o.gmv), 2) AS midnight_gmv,
        ROUND(AVG(o.gmv), 2) AS midnight_aov,
        ROUND(SUM(o.net_revenue), 2) AS midnight_net_revenue
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.status = 'DELIVERED' AND o.is_since_launch AND o.is_night
    GROUP BY o.customer_id, c.city
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN midnight_orders >= 5 THEN 'VIP Night Owl (5+ orders)'
            WHEN midnight_orders >= 2 THEN 'Repeat Night Owl (2-4 orders)'
            ELSE 'Single-Order Night Customer'
        END AS customer_segment
    FROM night_cust
)
SELECT
    customer_segment,
    COUNT(*) AS customers,
    SUM(midnight_orders) AS total_orders,
    ROUND(SUM(midnight_gmv), 2) AS total_gmv,
    ROUND(100.0 * SUM(midnight_gmv) / SUM(SUM(midnight_gmv)) OVER (), 2) AS gmv_share_pct
FROM segmented
GROUP BY customer_segment
ORDER BY total_gmv DESC;

-- Top 10 highest-value midnight customers (using internal customer_id only, no PII)
SELECT
    RANK() OVER (ORDER BY SUM(gmv) DESC) AS gmv_rank,
    customer_id,
    city,
    COUNT(*) AS midnight_orders,
    ROUND(SUM(gmv), 2) AS midnight_gmv,
    ROUND(AVG(gmv), 2) AS midnight_aov
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch AND is_night
GROUP BY customer_id, city
ORDER BY midnight_gmv DESC
LIMIT 10;
