-- OBSERVED. Daypart demand and price-band mix. Grain: hour.
SELECT order_hour, COUNT(*) orders, 1.0*COUNT(*)/(SELECT COUNT(*) FROM fact_takeout_order) order_share,
       AVG(price_mid_cny) avg_price_proxy, AVG(price_band_rank) avg_price_band,
       COUNT(DISTINCT user_id) buyers
FROM fact_takeout_order GROUP BY order_hour ORDER BY order_hour;
