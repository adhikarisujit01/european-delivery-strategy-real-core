-- OBSERVED TRD inputs, DERIVED micro-market structure. aoi (area of interest) vendor HHI and
-- brand share (poi_brand_id=8 is a default sentinel for 12,676 catalog vendors, excluded):
-- the cluster unit proposed for the DiD pilot. Grain: aoi with >=500 orders.
WITH aoi_orders AS (
  SELECT aoi_id, vendor_id, COUNT(*) n FROM fact_takeout_order
  WHERE aoi_id IS NOT NULL GROUP BY 1, 2),
tot AS (SELECT aoi_id, SUM(n) orders, COUNT(*) vendors FROM aoi_orders GROUP BY 1),
share AS (SELECT a.aoi_id, a.vendor_id, 1.0 * a.n / t.orders s
          FROM aoi_orders a JOIN tot t ON t.aoi_id = a.aoi_id),
hhi AS (SELECT aoi_id, SUM(s * s) hhi, MAX(s) top_vendor_share FROM share GROUP BY 1),
brand AS (
  SELECT o.aoi_id, AVG(d.poi_brand_id IS NOT NULL AND d.poi_brand_id NOT IN (0, 8)) brand_order_share
  FROM fact_takeout_order o LEFT JOIN dim_vendor d ON d.vendor_id = o.vendor_id
  WHERE o.aoi_id IS NOT NULL GROUP BY 1)
SELECT t.aoi_id, t.orders, t.vendors, ROUND(h.hhi, 5) vendor_hhi,
       ROUND(1.0 / h.hhi, 1) effective_vendors, ROUND(h.top_vendor_share, 4) top_vendor_share,
       ROUND(b.brand_order_share, 4) brand_order_share,
       NTILE(4) OVER (ORDER BY t.orders) demand_quartile
FROM tot t JOIN hhi h ON h.aoi_id = t.aoi_id JOIN brand b ON b.aoi_id = t.aoi_id
WHERE t.orders >= 500 ORDER BY t.orders DESC;
