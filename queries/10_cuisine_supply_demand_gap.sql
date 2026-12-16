-- OBSERVED. Cuisine supply (catalog) vs demand (orders). Grain: cuisine.
WITH demand AS (
  SELECT v.cuisine_id, COUNT(*) orders, COUNT(DISTINCT o.vendor_id) active_vendors, AVG(o.price_mid_cny) avg_price_proxy
  FROM fact_takeout_order o JOIN dim_vendor v ON v.vendor_id=o.vendor_id GROUP BY v.cuisine_id),
supply AS (SELECT cuisine_id, COUNT(*) catalog_vendors, AVG(poi_score) avg_poi_score FROM dim_vendor GROUP BY cuisine_id)
SELECT d.cuisine_id, d.orders, d.active_vendors, s.catalog_vendors,
       1.0*d.orders/d.active_vendors orders_per_active_vendor,
       1.0*d.active_vendors/s.catalog_vendors catalog_activation_rate,
       d.avg_price_proxy, s.avg_poi_score
FROM demand d JOIN supply s ON s.cuisine_id=d.cuisine_id ORDER BY d.orders DESC LIMIT 20;
