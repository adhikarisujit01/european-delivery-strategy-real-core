-- OBSERVED. Vendor score bands vs demand (association, not causal). Grain: score band.
WITH v AS (SELECT o.vendor_id, COUNT(*) orders, AVG(d.poi_score) poi_score, AVG(d.delivery_comment_avg_score) delivery_score
           FROM fact_takeout_order o JOIN dim_vendor d ON d.vendor_id=o.vendor_id GROUP BY o.vendor_id)
SELECT CASE WHEN poi_score<4.0 THEN '<4.0' WHEN poi_score<4.5 THEN '4.0-4.5' WHEN poi_score<4.8 THEN '4.5-4.8' ELSE '4.8+' END score_band,
       COUNT(*) vendors, AVG(orders) avg_orders, AVG(delivery_score) avg_delivery_score
FROM v GROUP BY score_band ORDER BY MIN(poi_score);
