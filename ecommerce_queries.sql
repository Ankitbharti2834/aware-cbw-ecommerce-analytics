-- ============================================================
-- Project 5: E-Commerce Analytics SQL Queries
-- Channels: awarecbw.com | awareindustrial.com | awaredefense.us
-- Aware Custom Biometric Wearables — Enterprise Internal
-- ============================================================

-- ── 1. Channel Revenue Summary ───────────────────────────────
SELECT
    channel,
    COUNT(DISTINCT order_id)        AS total_orders,
    SUM(units)                      AS total_units,
    ROUND(SUM(revenue), 2)          AS total_revenue_usd,
    ROUND(AVG(fulfillment_days), 1) AS avg_fulfillment_days,
    ROUND(AVG(CASE WHEN return_flag = 'Y' THEN 1.0 ELSE 0.0 END) * 100, 2) AS return_rate_pct
FROM fact_ecommerce_orders
GROUP BY channel
ORDER BY total_revenue_usd DESC;

-- ── 2. Monthly Revenue Trend by Product ──────────────────────
SELECT
    FORMAT(order_date, 'yyyy-MM') AS month,
    product,
    SUM(units)                    AS units_sold,
    SUM(revenue)                  AS revenue_usd,
    LAG(SUM(revenue)) OVER (PARTITION BY product ORDER BY FORMAT(order_date,'yyyy-MM')) AS prev_month_revenue,
    ROUND((SUM(revenue) - LAG(SUM(revenue)) OVER (PARTITION BY product ORDER BY FORMAT(order_date,'yyyy-MM')))
        / NULLIF(LAG(SUM(revenue)) OVER (PARTITION BY product ORDER BY FORMAT(order_date,'yyyy-MM')),0) * 100, 2) AS mom_growth_pct
FROM fact_ecommerce_orders
GROUP BY FORMAT(order_date,'yyyy-MM'), product
ORDER BY product, month;

-- ── 3. Customer Acquisition Source Performance ───────────────
SELECT
    ga_session_source,
    COUNT(DISTINCT order_id)   AS total_orders,
    SUM(revenue)               AS total_revenue,
    COUNT(DISTINCT CASE WHEN customer_type = 'New' THEN order_id END) AS new_customer_orders,
    ROUND(AVG(revenue), 2)     AS avg_order_value
FROM fact_ecommerce_orders
GROUP BY ga_session_source
ORDER BY total_revenue DESC;

-- ── 4. Defense Segment Fulfillment Performance ───────────────
SELECT
    segment,
    channel,
    COUNT(order_id)             AS orders,
    ROUND(AVG(fulfillment_days),1) AS avg_days,
    SUM(CASE WHEN fulfillment_days > 10 THEN 1 ELSE 0 END) AS late_fulfillments
FROM fact_ecommerce_orders
WHERE segment = 'Defense'
GROUP BY segment, channel;
