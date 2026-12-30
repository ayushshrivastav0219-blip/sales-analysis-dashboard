-- SQLite. Load with: python src/run_sql.py
-- "Sales" = net sales (after discount) on Completed orders only.
DROP VIEW IF EXISTS v_sales;
CREATE VIEW v_sales AS SELECT * FROM sales_fact WHERE status = 'Completed';

-- name: kpi_overall
SELECT ROUND(SUM(net_sales),2) total_sales, COUNT(DISTINCT order_id) orders,
       ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_order_value,
       COUNT(DISTINCT customer_id) customers, ROUND(SUM(profit),2) gross_profit,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct FROM v_sales;

-- name: by_year
SELECT substr(order_date,1,4) year, ROUND(SUM(net_sales),2) total_sales, COUNT(DISTINCT order_id) orders,
       ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_order_value,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct FROM v_sales GROUP BY 1 ORDER BY 1;

-- name: by_month
SELECT substr(order_date,1,7) month, ROUND(SUM(net_sales),2) total_sales, COUNT(DISTINCT order_id) orders,
       ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_order_value FROM v_sales GROUP BY 1 ORDER BY 1;

-- name: by_region
SELECT region, ROUND(SUM(net_sales),2) total_sales, COUNT(DISTINCT order_id) orders,
       ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_order_value,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct,
       ROUND(100.0*(SUM(CASE WHEN order_date>='2025' THEN net_sales END)/SUM(CASE WHEN order_date<'2025' THEN net_sales END)-1),1) yoy_pct
FROM v_sales GROUP BY 1 ORDER BY 2 DESC;

-- name: by_category
SELECT category, ROUND(SUM(net_sales),2) total_sales, COUNT(DISTINCT order_id) orders,
       ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_sales_per_order,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct, ROUND(SUM(profit),2) gross_profit,
       ROUND(100.0*(SUM(CASE WHEN order_date>='2025' THEN net_sales END)/SUM(CASE WHEN order_date<'2025' THEN net_sales END)-1),1) yoy_pct
FROM v_sales GROUP BY 1 ORDER BY 2 DESC;

-- name: region_category_month
SELECT substr(order_date,1,7) month, region, category, ROUND(SUM(net_sales),2) total_sales,
       COUNT(DISTINCT order_id) orders, ROUND(SUM(net_sales)/COUNT(DISTINCT order_id),2) avg_sales_per_order
FROM v_sales GROUP BY 1,2,3 ORDER BY 1,2,3;

-- name: top_products
SELECT product_name, category, ROUND(SUM(net_sales),2) total_sales, SUM(quantity) units,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct FROM v_sales GROUP BY 1,2 ORDER BY 3 DESC LIMIT 10;

-- name: segments
SELECT segment, COUNT(DISTINCT customer_id) customers, ROUND(SUM(net_sales),2) total_sales,
       ROUND(100.0*SUM(net_sales)/(SELECT SUM(net_sales) FROM v_sales),1) share_pct,
       ROUND(1.0*COUNT(DISTINCT order_id)/COUNT(DISTINCT customer_id),1) orders_per_customer
FROM v_sales GROUP BY 1 ORDER BY 3 DESC;

-- name: discount_bands
SELECT discount, COUNT(*) lines, ROUND(SUM(net_sales),2) total_sales,
       ROUND(100.0*SUM(profit)/SUM(net_sales),1) margin_pct, ROUND(AVG(quantity),2) units_per_line
FROM v_sales GROUP BY 1 ORDER BY 1;

-- name: leakage
SELECT status, COUNT(DISTINCT order_id) orders, ROUND(SUM(net_sales),2) value FROM sales_fact GROUP BY 1;

-- name: q4_share
SELECT substr(order_date,1,4) year,
       ROUND(100.0*SUM(CASE WHEN substr(order_date,6,2)>='10' THEN net_sales END)/SUM(net_sales),1) q4_share_pct
FROM v_sales GROUP BY 1;
