-- OBSERVED. Users active week 1, absent final week (anti-join), by first-week frequency. Grain: segment.
WITH w1 AS (SELECT user_id, COUNT(*) w1_orders FROM fact_takeout_order
            WHERE order_date < (SELECT date(MIN(order_date),'+7 days') FROM fact_takeout_order) GROUP BY user_id),
lastw AS (SELECT DISTINCT user_id FROM fact_takeout_order
          WHERE order_date >= (SELECT date(MAX(order_date),'-6 days') FROM fact_takeout_order))
SELECT CASE WHEN w1_orders=1 THEN '1 order' WHEN w1_orders<=3 THEN '2-3 orders' ELSE '4+ orders' END segment,
       COUNT(*) users, SUM(CASE WHEN l.user_id IS NULL THEN 1 ELSE 0 END) inactive_final_week,
       AVG(CASE WHEN l.user_id IS NULL THEN 1.0 ELSE 0 END) inactivity_rate
FROM w1 LEFT JOIN lastw l ON l.user_id=w1.user_id GROUP BY segment ORDER BY MIN(w1_orders);
