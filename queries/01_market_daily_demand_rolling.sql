-- OBSERVED (TRD real takeout). Daily demand with 7-day rolling mean and WoW growth. Grain: day.
WITH daily AS (
  SELECT order_date, COUNT(*) orders, COUNT(DISTINCT user_id) buyers,
         COUNT(DISTINCT vendor_id) active_vendors, AVG(price_mid_cny) avg_price_proxy
  FROM fact_takeout_order GROUP BY order_date)
SELECT *, AVG(orders) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) orders_7d_avg,
  1.0*orders/NULLIF(LAG(orders,7) OVER (ORDER BY order_date),0)-1 wow_growth
FROM daily ORDER BY order_date;
