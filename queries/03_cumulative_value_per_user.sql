-- OBSERVED orders, DERIVED price proxy (band midpoints). Cumulative spend proxy deciles. Grain: user.
WITH per_user AS (
  SELECT user_id, COUNT(*) orders, SUM(price_mid_cny) spend_proxy,
         COUNT(DISTINCT vendor_id) vendors_tried, MAX(order_date) last_order
  FROM fact_takeout_order GROUP BY user_id),
ranked AS (SELECT *, NTILE(10) OVER (ORDER BY spend_proxy) spend_decile,
                  PERCENT_RANK() OVER (ORDER BY orders) orders_pct_rank FROM per_user)
SELECT spend_decile, COUNT(*) users, AVG(orders) avg_orders, AVG(spend_proxy) avg_spend_proxy,
       SUM(spend_proxy)*1.0/(SELECT SUM(spend_proxy) FROM per_user) spend_share
FROM ranked GROUP BY spend_decile ORDER BY spend_decile;
