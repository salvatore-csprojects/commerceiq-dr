-- Isolated project views: existing dbo exercises are preserved.
USE CommerceIQ;
GO
CREATE OR ALTER VIEW cq.orders_clean AS
SELECT CAST(order_id AS VARCHAR(32)) AS order_id,
       CAST(customer_id AS VARCHAR(32)) AS customer_id,
       CAST(order_status AS VARCHAR(30)) AS order_status,
       TRY_CONVERT(DATETIME2,NULLIF(order_purchase_timestamp,''),120) AS purchase_at,
       TRY_CONVERT(DATETIME2,NULLIF(order_approved_at,''),120) AS approved_at,
       TRY_CONVERT(DATETIME2,NULLIF(order_delivered_customer_date,''),120) AS delivered_at,
       TRY_CONVERT(DATETIME2,NULLIF(order_estimated_delivery_date,''),120) AS estimated_at
FROM cq.raw_orders;
GO
CREATE OR ALTER VIEW cq.reviews_one AS
WITH ranked AS (
 SELECT CAST(order_id AS VARCHAR(32)) AS order_id,
        TRY_CONVERT(INT,review_score) AS review_score,
        ROW_NUMBER() OVER(PARTITION BY order_id ORDER BY review_answer_timestamp DESC,
          review_creation_date DESC,review_id DESC,
          CONVERT(VARCHAR(64),HASHBYTES('SHA2_256',CONCAT(review_comment_title,N'|',review_comment_message)),2) DESC,
          TRY_CONVERT(INT,review_score) DESC) AS rn
 FROM cq.raw_reviews WHERE TRY_CONVERT(INT,review_score) BETWEEN 1 AND 5
)
SELECT order_id,review_score FROM ranked WHERE rn=1;
GO
CREATE OR ALTER VIEW cq.orders_enriched AS
SELECT o.*,CAST(c.customer_unique_id AS VARCHAR(32)) AS customer_unique_id,
       CAST(c.customer_state AS VARCHAR(2)) AS customer_state,r.review_score,
       CASE WHEN o.order_status='delivered' AND o.delivered_at>=o.purchase_at AND o.estimated_at IS NOT NULL
            THEN CASE WHEN CAST(o.delivered_at AS DATE)>CAST(o.estimated_at AS DATE) THEN 1 ELSE 0 END END AS late,
       CASE WHEN o.delivered_at>=o.purchase_at THEN DATEDIFF_BIG(SECOND,o.purchase_at,o.delivered_at)/86400.0 END AS delivery_days
FROM cq.orders_clean o JOIN cq.raw_customers c ON o.customer_id=c.customer_id
LEFT JOIN cq.reviews_one r ON o.order_id=r.order_id;
GO
CREATE OR ALTER VIEW cq.items_enriched AS
SELECT o.*,TRY_CONVERT(INT,i.order_item_id) AS order_item_id,
       CAST(i.product_id AS VARCHAR(32)) AS product_id,CAST(i.seller_id AS VARCHAR(32)) AS seller_id,
       TRY_CONVERT(DECIMAL(12,2),NULLIF(i.price,'')) AS price,
       TRY_CONVERT(DECIMAL(12,2),NULLIF(i.freight_value,'')) AS freight,
       CAST(COALESCE(NULLIF(p.product_category_name,''),N'Sin categoria') AS NVARCHAR(100)) AS category
FROM cq.raw_items i JOIN cq.orders_enriched o ON i.order_id=o.order_id
LEFT JOIN cq.raw_products p ON i.product_id=p.product_id;
GO
-- Materialized analytical grains avoid repeatedly expanding multi-join views.
-- Names are project-owned; these derived tables can be rebuilt from immutable raw sources.
IF OBJECT_ID(N'cq.items_fact',N'U') IS NOT NULL DROP TABLE cq.items_fact;
IF OBJECT_ID(N'cq.orders_fact',N'U') IS NOT NULL DROP TABLE cq.orders_fact;
SELECT * INTO cq.orders_fact FROM cq.orders_enriched;
CREATE UNIQUE CLUSTERED INDEX ix_cq_order ON cq.orders_fact(order_id);
CREATE INDEX ix_cq_customer_purchase ON cq.orders_fact(customer_unique_id,purchase_at) INCLUDE(order_status,late,review_score);
SELECT o.*,TRY_CONVERT(INT,raw_i.order_item_id) AS order_item_id,
 CAST(raw_i.product_id AS VARCHAR(32)) AS product_id,CAST(raw_i.seller_id AS VARCHAR(32)) AS seller_id,
 TRY_CONVERT(DECIMAL(12,2),NULLIF(raw_i.price,'')) AS price,
 TRY_CONVERT(DECIMAL(12,2),NULLIF(raw_i.freight_value,'')) AS freight,
 CAST(COALESCE(NULLIF(p.product_category_name,''),N'Sin categoria') AS NVARCHAR(100)) AS category
INTO cq.items_fact
FROM cq.raw_items raw_i JOIN cq.orders_fact o ON raw_i.order_id=o.order_id
LEFT JOIN cq.raw_products p ON p.product_id=raw_i.product_id;
CREATE UNIQUE CLUSTERED INDEX ix_cq_item ON cq.items_fact(order_id,order_item_id);
CREATE INDEX ix_cq_item_category_date ON cq.items_fact(category,purchase_at) INCLUDE(price,order_status);
GO
