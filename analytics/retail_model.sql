-- The daily fact is a reproducible synthetic store/SKU/day simulation.
-- All currency fields are integer CAD cents. Inventory order is receipt -> sale -> waste.
DROP VIEW IF EXISTS monthly_sales;
CREATE VIEW monthly_sales AS
WITH monthly AS (
 SELECT substr(day, 1, 7) AS month_key, store_id, product_id, category_id,
        SUM(units_sold) AS units, SUM(net_sales_cents) AS sales_cents,
        SUM(cogs_cents) AS cogs_cents, SUM(discount_cents) AS discount_cents,
        SUM(CASE WHEN promo=1 THEN net_sales_cents ELSE 0 END) AS promo_sales_cents,
        SUM(demand_units) AS demand_units
 FROM fact_daily
 WHERE substr(day,6,2) <= '11'
 GROUP BY 1,2,3,4
)
SELECT m.*, CASE WHEN substr(m.month_key,1,4)='2026'
                 THEN CAST(ROUND(p.sales_cents*1.055,0) AS INTEGER) END AS target_sales_cents
FROM monthly m
LEFT JOIN monthly p
 ON p.month_key=printf('%04d-%s',CAST(substr(m.month_key,1,4) AS INTEGER)-1,substr(m.month_key,6,2))
 AND p.store_id=m.store_id AND p.product_id=m.product_id;

DROP VIEW IF EXISTS monthly_inventory;
CREATE VIEW monthly_inventory AS
SELECT substr(day,1,7) AS month_key, store_id, product_id, category_id,
       COUNT(*) AS observed_sku_days,
       SUM(CASE WHEN lost_units>0 THEN 1 ELSE 0 END) AS stockout_sku_days,
       SUM(demand_units) AS demand_units, SUM(units_sold) AS fulfilled_units,
       SUM(lost_units) AS lost_units, SUM(lost_sales_cents) AS lost_sales_cents,
       SUM(waste_units) AS waste_units, SUM(waste_cost_cents) AS waste_cost_cents,
       SUM(closing_units*unit_cost_cents) AS closing_inventory_value_day_sum_cents,
       SUM(receipt_units) AS receipt_units
FROM fact_daily WHERE substr(day,6,2)<='11'
GROUP BY 1,2,3,4;

DROP VIEW IF EXISTS weekly_demand;
CREATE VIEW weekly_demand AS
SELECT week_start,store_id,category_id,SUM(demand_units) AS demand_units,
       COUNT(DISTINCT day) AS days_in_week
FROM fact_daily
GROUP BY 1,2,3
HAVING COUNT(DISTINCT day)=7;

-- One-week-ahead walk-forward forecasts: both use information available before forecast week.
-- Rolling average uses four complete preceding weeks; seasonal naive uses the week 364 days earlier.
DROP VIEW IF EXISTS forecast_holdout;
CREATE VIEW forecast_holdout AS
WITH windows AS (
 SELECT week_start,store_id,category_id,demand_units,
   ROUND(AVG(demand_units) OVER(
    PARTITION BY store_id,category_id ORDER BY week_start
    ROWS BETWEEN 4 PRECEDING AND 1 PRECEDING),0) AS rolling4,
   LAG(demand_units,52) OVER(PARTITION BY store_id,category_id ORDER BY week_start) AS seasonal52
 FROM weekly_demand
)
SELECT week_start,store_id,category_id,demand_units AS actual_units,
       CAST(rolling4 AS INTEGER) AS rolling4_units, CAST(seasonal52 AS INTEGER) AS seasonal52_units,
       ABS(demand_units-CAST(rolling4 AS INTEGER)) AS rolling_abs_error,
       ABS(demand_units-CAST(seasonal52 AS INTEGER)) AS seasonal_abs_error,
       CAST(rolling4 AS INTEGER)-demand_units AS rolling_bias_units,
       CAST(seasonal52 AS INTEGER)-demand_units AS seasonal_bias_units
FROM windows WHERE week_start BETWEEN '2026-09-07' AND '2026-11-23'
AND rolling4 IS NOT NULL AND seasonal52 IS NOT NULL;

-- Hiring-friendly analytical SQL: store ranking and contribution, with safe denominator.
DROP VIEW IF EXISTS store_scorecard;
CREATE VIEW store_scorecard AS
WITH rollup AS (
 SELECT store_id,
  SUM(CASE WHEN substr(month_key,1,4)='2026' THEN sales_cents ELSE 0 END) AS current_sales,
  SUM(CASE WHEN substr(month_key,1,4)='2025' THEN sales_cents ELSE 0 END) AS prior_sales,
  SUM(CASE WHEN substr(month_key,1,4)='2026' THEN cogs_cents ELSE 0 END) AS current_cogs,
  SUM(COALESCE(target_sales_cents,0)) AS current_target
 FROM monthly_sales GROUP BY store_id
)
SELECT store_id,current_sales,prior_sales,current_sales-current_cogs AS gross_profit,
 current_target,
 ROUND(100.0*(current_sales-prior_sales)/NULLIF(prior_sales,0),2) AS yoy_pct,
 ROUND(100.0*(current_sales-current_cogs)/NULLIF(current_sales,0),2) AS margin_pct,
 ROUND(100.0*current_sales/NULLIF(SUM(current_sales) OVER(),0),2) AS contribution_pct,
 DENSE_RANK() OVER(ORDER BY current_sales DESC) AS sales_rank
FROM rollup;
