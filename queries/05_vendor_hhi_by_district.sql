-- OBSERVED. Herfindahl concentration of vendor order share within each district. Grain: district.
WITH share AS (
  SELECT district_id, vendor_id, COUNT(*) orders,
         1.0*COUNT(*)/SUM(COUNT(*)) OVER (PARTITION BY district_id) share
  FROM fact_takeout_order GROUP BY district_id, vendor_id)
SELECT district_id, COUNT(*) active_vendors, SUM(orders) orders,
       SUM(share*share) hhi, 1.0/SUM(share*share) effective_vendors, MAX(share) top_vendor_share
FROM share GROUP BY district_id ORDER BY hhi DESC;
