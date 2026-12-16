-- OBSERVED inputs, DERIVED growth. Recursive calendar gap-fill x district, rolling 7d demand,
-- week-over-week growth with LAG. Grain: district x calendar day (all 21 days present per district).
WITH RECURSIVE cal(d) AS (
  SELECT date((SELECT MIN(order_date) FROM fact_takeout_order))
  UNION ALL SELECT date(d, '+1 day') FROM cal
  WHERE d < date((SELECT MAX(order_date) FROM fact_takeout_order))),
daily AS (
  SELECT district_id, date(order_date) d, COUNT(*) orders, COUNT(DISTINCT user_id) buyers
  FROM fact_takeout_order GROUP BY 1, 2),
grid AS (
  SELECT dist.district_id, cal.d, COALESCE(daily.orders, 0) orders, COALESCE(daily.buyers, 0) buyers
  FROM (SELECT DISTINCT district_id FROM fact_takeout_order) dist
  CROSS JOIN cal LEFT JOIN daily ON daily.district_id = dist.district_id AND daily.d = cal.d),
rolled AS (
  SELECT *, AVG(orders) OVER w7 AS orders_7d_avg,
         LAG(orders, 7) OVER (PARTITION BY district_id ORDER BY d) AS orders_7d_ago
  FROM grid WINDOW w7 AS (PARTITION BY district_id ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW))
SELECT district_id, d AS order_date, orders, buyers, ROUND(orders_7d_avg, 1) orders_7d_avg,
       CASE WHEN orders_7d_ago > 0 THEN ROUND(1.0 * orders / orders_7d_ago - 1, 4) END wow_growth
FROM rolled ORDER BY district_id, d;
