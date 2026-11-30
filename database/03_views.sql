-- 04_views

USE `inventory_db`;

-- 1.商品庫存查詢
CREATE OR REPLACE VIEW 商品庫存_檢視 AS
SELECT
    product_id '商品ID',
    product_code '商品編號',
    product_name '商品名稱',
    category '類別',
    price '單價',
    quantity as '庫存數量',
    CASE
        WHEN quantity = 0 THEN '無庫存'
        WHEN quantity <= 20 THEN '低庫存'
        ELSE '庫存正常'
    END AS '狀態'
FROM product;
SELECT * FROM 商品庫存_檢視;


-- 2.商品銷售統計查詢
CREATE OR REPLACE VIEW 商品銷售統計_檢視 AS
SELECT
    p.product_id '商品ID',
    p.product_code '商品編號',
    p.product_name '商品名稱',
    p.category '類別',
    SUM(soi.quantity) AS '銷售總數',
    SUM(soi.subtotal) AS '銷售總金額'
FROM product p
LEFT JOIN sales_order_item soi
    ON p.product_id = soi.product_id
GROUP BY
    p.product_id,
    p.product_code,
    p.product_name,
    p.category;
SELECT * FROM 商品銷售統計_檢視;


-- 3.銷售明細查詢
CREATE OR REPLACE VIEW 銷售單明細_檢視 AS
SELECT
    so.sales_order_id '銷售單編號',
    so.sales_date '銷售日期',
    c.customer_name '客戶名稱',
    p.product_code '商品編號',
    p.product_name '商品名稱',
    soi.quantity '數量',
    soi.sales_price '售價',
    soi.subtotal '小計',
    so.total_amount '總金額',
    so.status '訂單狀態',
    so.payment_method '付款方式'
FROM sales_order so
INNER JOIN customer c
    ON so.customer_id = c.customer_id
INNER JOIN sales_order_item soi
    ON so.sales_order_id = soi.sales_order_id
INNER JOIN product p
    ON soi.product_id = p.product_id ;
SELECT * FROM 銷售單明細_檢視;


-- 4.銷售單彙總
-- 把 "3.銷售明細查詢"「一個商品一筆」的銷售明細，整理成「一張銷售單一筆」的銷售單彙總。
CREATE OR REPLACE VIEW 銷售單彙總_檢視 AS
SELECT
    so.sales_order_id AS '銷售單編號',
    so.sales_date AS '銷售日期',
    c.customer_name AS '客戶名稱',
    GROUP_CONCAT(p.product_code ORDER BY p.product_code SEPARATOR '、') AS '商品編號',
    GROUP_CONCAT(p.product_name ORDER BY p.product_code SEPARATOR '、') AS '商品名稱',
    SUM(soi.quantity) AS '商品總數量',
    SUM(soi.subtotal) AS '銷售總金額',
    so.total_amount AS '總金額',
    so.status AS '訂單狀態',
    so.payment_method AS '付款方式'
FROM sales_order so
INNER JOIN customer c
    ON so.customer_id = c.customer_id
INNER JOIN sales_order_item soi
    ON so.sales_order_id = soi.sales_order_id
INNER JOIN product p
    ON soi.product_id = p.product_id
GROUP BY
    so.sales_order_id,
    so.sales_date,
    c.customer_name,
    so.total_amount,
    so.status,
    so.payment_method;
SELECT *FROM 銷售單彙總_檢視;


-- 5.即將斷貨清單
CREATE OR REPLACE VIEW 即將斷貨清單_檢視 AS
SELECT
    product_id AS '商品ID',
    product_code AS '商品編號',
    product_name AS '商品名稱',
    category AS '類別',
    quantity AS '庫存數量'
FROM product
WHERE quantity <= 30
ORDER BY quantity ASC;

SELECT * FROM 即將斷貨清單_檢視;
