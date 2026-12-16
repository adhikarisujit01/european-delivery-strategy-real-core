-- OBSERVED inputs (price-band midpoint proxy), DERIVED curve. First-observed-week cohort cumulative
-- spend proxy per cohort user by week offset, running SUM window. Conditional on repeat-user sample.
-- Grain: cohort week x week offset.
WITH firsts AS (SELECT user_id, MIN(order_date) first_date FROM fact_takeout_order GROUP BY user_id),
cohort AS (SELECT user_id, CAST(strftime('%W', first_date) AS INT) cohort_week, first_date FROM firsts),
sizes AS (SELECT cohort_week, COUNT(*) cohort_users FROM cohort GROUP BY 1),
weekly AS (
  SELECT c.cohort_week,
         CAST((julianday(o.order_date) - julianday(c.first_date)) / 7 AS INT) week_offset,
         COUNT(*) orders, SUM(o.price_mid_cny) spend_proxy_cny, COUNT(DISTINCT o.user_id) active_users
  FROM fact_takeout_order o JOIN cohort c ON c.user_id = o.user_id GROUP BY 1, 2)
SELECT w.cohort_week, w.week_offset, s.cohort_users, w.active_users, w.orders,
       ROUND(w.spend_proxy_cny, 0) spend_proxy_cny,
       ROUND(SUM(w.spend_proxy_cny) OVER (PARTITION BY w.cohort_week ORDER BY w.week_offset
             ROWS UNBOUNDED PRECEDING) / s.cohort_users, 2) cum_spend_proxy_per_cohort_user_cny,
       ROUND(SUM(w.orders) OVER (PARTITION BY w.cohort_week ORDER BY w.week_offset
             ROWS UNBOUNDED PRECEDING) * 1.0 / s.cohort_users, 3) cum_orders_per_cohort_user
FROM weekly w JOIN sizes s ON s.cohort_week = w.cohort_week ORDER BY 1, 2;
