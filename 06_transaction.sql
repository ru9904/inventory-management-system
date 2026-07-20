-- 06_transaction.sql

USE `inventory_db`;

-- -----------------------------------
-- 成功版
-- -----------------------------------
START TRANSACTION;

-- 1. 建立銷售單
INSERT INTO sales_order
(customer_id, sales_date, total_amount, status, payment_method)
VALUES
(1, NOW(), 0, '已完成', '現金');

-- 2. 取得剛剛新增的銷售單編號
SET @sales_order_id = LAST_INSERT_ID();

-- 3. 新增銷售明細
INSERT INTO sales_order_item
(sales_order_id, product_id, quantity, sales_price)
VALUES
(@sales_order_id, 1, 10, 69.00);

-- 4.新增庫存異動紀錄，Trigger 會自動扣除商品庫存
INSERT INTO inventory_record
(product_id, record_time, change_type, change_quantity)
VALUES
(1, NOW(), '出庫', -10);

COMMIT;


-- ----------------------------------------
-- 失敗版（把COMMIT 改成ROLLBACK，示範全部取消）
-- ----------------------------------------
SELECT COUNT(*) AS 執行前筆數 FROM sales_order;

START TRANSACTION;

INSERT INTO sales_order
(customer_id, sales_date, total_amount, status, payment_method)
VALUES
(1, NOW(), 0, '待處理', '現金');

SELECT COUNT(*) AS 交易中筆數 FROM sales_order;

ROLLBACK;

SELECT COUNT(*) AS 回滾後筆數 FROM sales_order;
