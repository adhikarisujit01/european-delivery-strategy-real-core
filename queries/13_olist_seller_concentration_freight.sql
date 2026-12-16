-- OBSERVED (Olist). Seller concentration and freight burden by seller state. Grain: state.
WITH s AS (
  SELECT sel.seller_state, i.seller_id, SUM(i.price) gmv, SUM(i.freight_value) freight, COUNT(DISTINCT i.order_id) orders
  FROM olist_items i JOIN olist_sellers sel ON sel.seller_id=i.seller_id GROUP BY 1,2),
share AS (SELECT *, 1.0*gmv/SUM(gmv) OVER (PARTITION BY seller_state) share FROM s)
SELECT seller_state, COUNT(*) sellers, SUM(orders) orders, SUM(gmv) gmv_brl,
       SUM(freight)/SUM(gmv) freight_to_gmv, SUM(share*share) seller_hhi
FROM share GROUP BY seller_state HAVING SUM(orders)>=500 ORDER BY gmv_brl DESC;
