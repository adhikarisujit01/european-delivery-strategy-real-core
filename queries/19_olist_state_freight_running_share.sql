-- OBSERVED Olist inputs, DERIVED burden. Customer-state GMV/freight with RANK, cumulative GMV
-- share (running SUM window) and freight burden vs national average. Grain: customer state.
WITH st AS (
  SELECT c.customer_state state, COUNT(DISTINCT o.order_id) orders,
         SUM(i.price) gmv_brl, SUM(i.freight_value) freight_brl
  FROM olist_orders o
  JOIN olist_customers c ON c.customer_id = o.customer_id
  JOIN olist_items i ON i.order_id = o.order_id
  WHERE o.order_status = 'delivered'
  GROUP BY 1)
SELECT state, orders, ROUND(gmv_brl, 0) gmv_brl, ROUND(freight_brl, 0) freight_brl,
       ROUND(freight_brl / gmv_brl, 4) freight_to_gmv,
       ROUND((freight_brl / gmv_brl) / (SUM(freight_brl) OVER () / SUM(gmv_brl) OVER ()), 3) burden_vs_national,
       RANK() OVER (ORDER BY gmv_brl DESC) gmv_rank,
       ROUND(SUM(gmv_brl) OVER (ORDER BY gmv_brl DESC ROWS UNBOUNDED PRECEDING) / SUM(gmv_brl) OVER (), 4) cum_gmv_share
FROM st ORDER BY gmv_rank;
