-- 12 complete SQL Server/T-SQL analyses. Brazil, BRL; no Dominican geography.
USE CommerceIQ;
GO
SET NOCOUNT ON;

-- 01. Universe and statuses, order grain.
SELECT order_status,COUNT_BIG(*) AS orders FROM cq.orders_clean GROUP BY order_status ORDER BY orders DESC;

-- 02. Date coverage; missing months require a calendar, not a demand assumption.
SELECT CONVERT(CHAR(7),purchase_at,120) AS month,COUNT_BIG(*) AS orders,
 SUM(CASE WHEN order_status='delivered' THEN 1 ELSE 0 END) AS delivered,
 MIN(purchase_at) AS first_purchase,MAX(purchase_at) AS last_purchase
FROM cq.orders_clean GROUP BY CONVERT(CHAR(7),purchase_at,120) ORDER BY month;

-- 03. Historical category ranking, reconciles earlier exercises.
SELECT category,COUNT_BIG(*) AS units,SUM(price) AS value_brl,AVG(price) AS average_item_brl,
 100.0*SUM(price)/NULLIF(SUM(SUM(price)) OVER(),0) AS value_share_pct
FROM cq.items_fact WHERE order_status='delivered' GROUP BY category ORDER BY value_brl DESC;

-- 04. Same commercial ranking within the provisional analysis window.
SELECT category,COUNT_BIG(*) AS units,COUNT(DISTINCT order_id) AS orders,SUM(price) AS value_brl,
 AVG(price) AS average_item_brl,100.0*SUM(price)/NULLIF(SUM(SUM(price)) OVER(),0) AS value_share_pct
FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801'
GROUP BY category ORDER BY value_brl DESC;

-- 05. Monthly totals and lag. All months in this window are present in source.
WITH monthly AS (
 SELECT CONVERT(CHAR(7),purchase_at,120) AS month,COUNT_BIG(*) AS units,SUM(price) AS value_brl
 FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801'
 GROUP BY CONVERT(CHAR(7),purchase_at,120)
), previous AS (SELECT *,LAG(value_brl) OVER(ORDER BY month) AS prior_value FROM monthly)
SELECT *,100.0*(value_brl-prior_value)/NULLIF(prior_value,0) AS mom_pct FROM previous ORDER BY month;

-- 06. Category monthly grid: absent sales -> zero, not a skipped month.
WITH months AS (SELECT CAST('20170201' AS DATE) AS month UNION ALL SELECT DATEADD(MONTH,1,month) FROM months WHERE month<'20180701'),
categories AS (SELECT DISTINCT category FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801'),
sales AS (SELECT category,DATEFROMPARTS(YEAR(purchase_at),MONTH(purchase_at),1) AS month,SUM(price) AS value_brl
 FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801'
 GROUP BY category,DATEFROMPARTS(YEAR(purchase_at),MONTH(purchase_at),1))
SELECT c.category,m.month,COALESCE(s.value_brl,0) AS value_brl
FROM categories c CROSS JOIN months m LEFT JOIN sales s ON s.category=c.category AND s.month=m.month
ORDER BY c.category,m.month OPTION(MAXRECURSION 100);

-- 07. Matched Feb-Jul growth, not mismatched years.
WITH values_by_year AS (
 SELECT category,SUM(CASE WHEN YEAR(purchase_at)=2017 THEN price ELSE 0 END) AS value_2017,
 SUM(CASE WHEN YEAR(purchase_at)=2018 THEN price ELSE 0 END) AS value_2018
 FROM cq.items_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801' AND MONTH(purchase_at) BETWEEN 2 AND 7 GROUP BY category)
SELECT *,100.0*(value_2018-value_2017)/NULLIF(value_2017,0) AS growth_pct FROM values_by_year ORDER BY value_2018 DESC;

-- 08. Distinct order-category bridge: no item-driven review or delay weighting.
WITH bridge AS (SELECT DISTINCT category,order_id FROM cq.items_fact
 WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801')
SELECT b.category,COUNT_BIG(*) AS orders,COUNT(o.late) AS eligible_orders,
 100.0*SUM(o.late)/NULLIF(COUNT(o.late),0) AS late_pct,
 AVG(CAST(o.review_score AS FLOAT)) AS mean_review,100.0*COUNT(o.review_score)/COUNT_BIG(*) AS review_coverage_pct
FROM bridge b JOIN cq.orders_fact o ON b.order_id=o.order_id GROUP BY b.category ORDER BY orders DESC;

-- 09. Brazilian customer states; not Santo Domingo municipalities.
SELECT customer_state,COUNT_BIG(*) AS orders,COUNT(late) AS eligible_orders,
 100.0*SUM(late)/NULLIF(COUNT(late),0) AS late_pct,AVG(CAST(review_score AS FLOAT)) AS mean_review
FROM cq.orders_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801'
GROUP BY customer_state ORDER BY late_pct DESC;

-- 10. Delay-review association, not causal effect.
SELECT late,COUNT_BIG(*) AS orders,COUNT(review_score) AS reviewed,AVG(CAST(review_score AS FLOAT)) AS mean_review
FROM cq.orders_fact WHERE order_status='delivered' AND purchase_at>='20170201' AND purchase_at<'20180801' AND late IS NOT NULL
GROUP BY late;

-- 11. Recompra a 90 días with complete follow-up; first observed history retained.
WITH purchases AS (SELECT customer_unique_id,purchase_at FROM cq.orders_fact WHERE order_status='delivered' AND purchase_at<'20180801'),
firsts AS (SELECT customer_unique_id,MIN(purchase_at) AS first_at FROM purchases GROUP BY customer_unique_id),
eligible AS (SELECT * FROM firsts WHERE first_at>='20170201' AND first_at<=DATEADD(DAY,-90,CAST('20180801' AS DATETIME2))),
flags AS (SELECT e.customer_unique_id,CASE WHEN EXISTS(SELECT 1 FROM purchases p WHERE p.customer_unique_id=e.customer_unique_id AND p.purchase_at>e.first_at AND p.purchase_at<=DATEADD(DAY,90,e.first_at)) THEN 1 ELSE 0 END AS repeat90 FROM eligible e)
SELECT COUNT_BIG(*) AS eligible_customers,SUM(repeat90) AS repeaters,100.0*SUM(repeat90)/NULLIF(COUNT_BIG(*),0) AS repeat90_pct FROM flags;

-- 12. Monthly customer cohorts. Missing output ages must be interpreted with observability.
WITH purchases AS (SELECT customer_unique_id,purchase_at FROM cq.orders_fact WHERE order_status='delivered' AND purchase_at<'20180801'),
firsts AS (SELECT customer_unique_id,MIN(purchase_at) AS first_at FROM purchases GROUP BY customer_unique_id),
cohorts AS (SELECT p.customer_unique_id,CONVERT(CHAR(7),f.first_at,120) AS cohort,DATEDIFF(MONTH,f.first_at,p.purchase_at) AS age_month
 FROM purchases p JOIN firsts f ON p.customer_unique_id=f.customer_unique_id WHERE f.first_at>='20170201'),
counts AS (SELECT cohort,age_month,COUNT(DISTINCT customer_unique_id) AS customers FROM cohorts GROUP BY cohort,age_month)
SELECT *,100.0*customers/MAX(CASE WHEN age_month=0 THEN customers END) OVER(PARTITION BY cohort) AS retention_pct
FROM counts ORDER BY cohort,age_month;
