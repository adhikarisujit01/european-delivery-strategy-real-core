-- OBSERVED inputs, DERIVED mobility. Vendor order-share rank in week 1 vs week 3 (RANK windows),
-- entrants/exits via FULL OUTER JOIN emulation. Grain: vendor active in either week.
WITH wk AS (
  SELECT vendor_id,
         CASE WHEN date(order_date) <= '2021-03-07' THEN 1
              WHEN date(order_date) >= '2021-03-15' THEN 3 END wk,
         COUNT(*) orders
  FROM fact_takeout_order GROUP BY 1, 2),
ranked AS (
  SELECT vendor_id, wk, orders,
         RANK() OVER (PARTITION BY wk ORDER BY orders DESC) rnk,
         1.0 * orders / SUM(orders) OVER (PARTITION BY wk) share
  FROM wk WHERE wk IS NOT NULL),
w1 AS (SELECT * FROM ranked WHERE wk = 1), w3 AS (SELECT * FROM ranked WHERE wk = 3),
joined AS (
  SELECT w1.vendor_id vid, w1.rnk r1, w3.rnk r3, w1.share s1, w3.share s3 FROM w1 LEFT JOIN w3 USING (vendor_id)
  UNION ALL
  SELECT w3.vendor_id, NULL, w3.rnk, NULL, w3.share FROM w3 LEFT JOIN w1 USING (vendor_id) WHERE w1.vendor_id IS NULL)
SELECT vid vendor_id, r1 rank_week1, r3 rank_week3,
       CASE WHEN r1 IS NULL THEN 'entrant' WHEN r3 IS NULL THEN 'exit'
            WHEN r3 < r1 THEN 'climber' WHEN r3 > r1 THEN 'faller' ELSE 'stable' END mobility,
       ROUND(COALESCE(s1, 0), 6) share_week1, ROUND(COALESCE(s3, 0), 6) share_week3,
       ROUND(COALESCE(s3, 0) - COALESCE(s1, 0), 6) share_delta
FROM joined ORDER BY COALESCE(r3, 999999), COALESCE(r1, 999999);
