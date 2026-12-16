-- OBSERVED Olist products/items. Freight physics: freight per kg and per litre by weight band
-- (NTILE), showing where delivery cost discipline binds. Grain: product weight decile.
WITH items AS (
  SELECT i.price, i.freight_value, p.product_weight_g / 1000.0 kg,
         p.product_length_cm * p.product_height_cm * p.product_width_cm / 1000.0 litres
  FROM olist_items i JOIN olist_products p ON p.product_id = i.product_id
  WHERE p.product_weight_g > 0),
banded AS (SELECT *, NTILE(10) OVER (ORDER BY kg) weight_decile FROM items)
SELECT weight_decile, COUNT(*) items, ROUND(AVG(kg), 2) mean_kg, ROUND(AVG(litres), 2) mean_litres,
       ROUND(AVG(price), 2) mean_price_brl, ROUND(AVG(freight_value), 2) mean_freight_brl,
       ROUND(SUM(freight_value) / SUM(price), 4) freight_to_gmv,
       ROUND(AVG(freight_value / kg), 2) mean_freight_per_kg_brl,
       ROUND(AVG(freight_value / NULLIF(litres, 0)), 2) mean_freight_per_litre_brl
FROM banded GROUP BY weight_decile ORDER BY weight_decile;
