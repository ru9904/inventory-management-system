-- 03_data

USE `inventory_db`;

-- 1. 新增供應商資料
INSERT INTO supplier
(supplier_name, contact_person, phone, email, city, address)
VALUES
('東京文具批發', '田中太郎', '03-1111-2222', 'tanaka@example.com', '東京都', '新宿區1-1-1'),
('大阪生活雜貨', '佐藤花子', '06-3333-4444', 'sato@example.com', '大阪市', '中央區2-2-2'),
('台北設計選物', '陳大天', '02-5555-6666', 'chen@example.com', '台北市', '大安區3-3-3'),
('京都手作文具', '山田美咲', '075-777-8888', 'yamada@example.com', '京都市', '中京區4-4-4'),
('台中生活百貨', '李小華', '04-2222-3333', 'lee@example.com', '台中市', '北區學士路88號');


-- 2. 新增客戶資料
INSERT INTO customer
(customer_name, contact_person, phone, email, city, address)
VALUES
('Mina選物店', '林小姐', '0911-111-111', 'mina@example.com', '台中市', '西區公益路100號'),
('Neko生活館', '王先生', '0922-222-222', 'neko@example.com', '高雄市', '前金區中正路200號'),
('Miao雜貨鋪', '黃小姐', '0933-333-333', 'miao@example.com', '台南市', '東區文化路300號'),
('日光文具店', '張小姐', '0944-444-444', 'sunny@example.com', '台北市', '信義區松仁路50號'),
('小森生活選品', '陳先生', '0955-555-555', 'forest@example.com', '新竹市', '東區光復路120號'),
('暖暖雜貨屋', '劉小姐', '0966-666-666', 'warm@example.com', '基隆市', '暖暖區源遠路66號');


-- 3. 新增商品資料
INSERT INTO product
(product_code, product_name, category, price)
VALUES
('A000001', '貓咪便條紙', '文具', 69.00),
('A000002', '日系原子筆', '文具', 29.00),
('A000003', '透明收納盒', '收納', 149.00),
('A000004', '可愛貼紙組', '文具', 49.00),
('A000005', '帆布筆袋', '文具', 129.00),
('A000006', '木質桌上收納架', '收納', 399.00),
('A000007', '和風紙膠帶', '文具', 89.00),
('A000008', '迷你隨身鏡', '生活用品', 159.00),
('A000009', '棉麻購物袋', '生活用品', 249.00),
('A000010', '動物造型迴紋針', '文具', 59.00);


-- 4. 新增採購單資料
INSERT INTO purchase_order
(supplier_id, purchase_date, total_amount, status, payment_method)
VALUES
(1, '2026-05-01 10:00:00', 0, '已完成', '轉帳'),
(2, '2026-05-03 14:30:00', 0, '已完成', '信用卡'),
(3, '2026-05-05 09:20:00', 0, '已完成', '現金'),
(1, '2026-05-07 11:00:00', 0, '已完成', '轉帳'),
(2, '2026-05-08 13:30:00', 0, '已完成', '轉帳'),
(3, '2026-05-09 15:00:00', 0, '已完成', '信用卡'),
(4, '2026-05-13 10:30:00', 0, '已完成', '現金');


-- 5. 新增採購單明細資料
INSERT INTO purchase_order_item
(purchase_order_id, product_id, quantity, purchase_price)
VALUES
(1, 1, 50, 35.00),
(1, 2, 100, 12.00),
(2, 3, 50, 80.00),
(3, 4, 120, 20.00),
(4, 5, 60, 55.00),
(4, 7, 80, 38.00),
(5, 6, 35, 210.00),
(6, 8, 50, 75.00),
(6, 9, 45, 120.00),
(7, 10, 100, 20.00);


-- 6. 新增銷售單資料
INSERT INTO sales_order
(customer_id, sales_date, total_amount, status, payment_method)
VALUES
(1, '2026-05-10 11:00:00', 0, '已完成', '現金'),
(2, '2026-05-11 15:00:00', 0, '已完成', '信用卡'),
(3, '2026-05-12 16:30:00', 0, '已完成', '轉帳'),
(4, '2026-05-14 10:00:00', 0, '已完成', '信用卡'),
(1, '2026-05-15 14:00:00', 0, '已完成', '轉帳'),
(5, '2026-05-16 16:00:00', 0, '已完成', '現金'),
(2, '2026-05-18 11:30:00', 0, '已完成', '信用卡'),
(6, '2026-05-20 13:00:00', 0, '已完成', '轉帳'),
(3, '2026-05-22 17:00:00', 0, '已完成', '現金');


-- 7. 新增銷售單明細資料
INSERT INTO sales_order_item
(sales_order_id, product_id, quantity, sales_price)
VALUES
(1, 1, 10, 69.00),
(1, 2, 10, 29.00),
(2, 3, 10, 149.00),
(3, 4, 20, 49.00),
(4, 5, 12, 129.00),
(4, 7, 15, 89.00),
(5, 6, 5, 399.00),
(5, 8, 7, 159.00),
(6, 9, 9, 249.00),
(6, 10, 20, 59.00),
(7, 5, 8, 129.00),
(7, 6, 3, 399.00),
(8, 7, 10, 89.00),
(8, 8, 6, 159.00),
(9, 9, 4, 249.00),
(9, 10, 15, 59.00);


-- 8. 新增庫存紀錄資料 (入庫數量 - 出庫數量 = product.quantity)
INSERT INTO inventory_record
(product_id, record_time, change_type, change_quantity)
VALUES
-- 採購入庫：對應 purchase_order_item
(1, '2026-05-01 10:00:00', '入庫', 50),
(2, '2026-05-01 10:00:00', '入庫', 100),
(3, '2026-05-03 14:30:00', '入庫', 50),
(4, '2026-05-05 09:20:00', '入庫', 120),

-- 銷售出庫：對應 sales_order_item
(1, '2026-05-10 11:00:00', '出庫', -10),
(2, '2026-05-10 11:00:00', '出庫', -10),
(3, '2026-05-11 15:00:00', '出庫', -10),
(4, '2026-05-12 16:30:00', '出庫', -20),

-- 新增商品採購入庫
(5, '2026-05-07 11:00:00', '入庫', 60),
(7, '2026-05-07 11:00:00', '入庫', 80),
(6, '2026-05-08 13:30:00', '入庫', 35),
(8, '2026-05-09 15:00:00', '入庫', 50),
(9, '2026-05-09 15:00:00', '入庫', 45),
(10, '2026-05-13 10:30:00', '入庫', 100),

-- 新增商品銷售出庫
(5, '2026-05-14 10:00:00', '出庫', -12),
(7, '2026-05-14 10:00:00', '出庫', -15),
(6, '2026-05-15 14:00:00', '出庫', -5),
(8, '2026-05-15 14:00:00', '出庫', -7),
(9, '2026-05-16 16:00:00', '出庫', -9),
(10, '2026-05-16 16:00:00', '出庫', -20),
(5, '2026-05-18 11:30:00', '出庫', -8),
(6, '2026-05-18 11:30:00', '出庫', -3),
(7, '2026-05-20 13:00:00', '出庫', -10),
(8, '2026-05-20 13:00:00', '出庫', -6),
(9, '2026-05-22 17:00:00', '出庫', -4),
(10, '2026-05-22 17:00:00', '出庫', -15);



-- SELECT 1：看全部（必含 SELECT *）
SELECT * FROM customer;


-- SELECT 2：用 WHERE 篩選
SELECT customer_name, phone
FROM customer
WHERE city = '台中市';


-- SELECT 3：用 ORDER BY 排序
SELECT *
FROM supplier
ORDER BY supplier_id ASC;


-- SELECT 4 : 查詢文具類商品，並依單價由高到低排序
SELECT * FROM product
WHERE category = '文具'
ORDER BY price DESC;


-- SELECT 5 : 找出售價大於 30 元，且單筆銷售數量最高的商品
SELECT
	soi.sales_order_id AS 銷售單編號,
    p.product_code AS 商品編號,
    p.product_name AS 商品名稱,
    soi.sales_price AS 售價,
	soi.quantity AS 單筆銷售數量

FROM product p
INNER JOIN sales_order_item soi ON p.product_id = soi.product_id
WHERE soi.sales_price > 30
ORDER BY soi.quantity DESC
LIMIT 1;


-- SELECT 6 : 找出 2026-05-11 起的銷售單明細，並依銷售單總金額由小到大排序
SELECT
    so.sales_order_id AS 銷售單編號,
    c.customer_name AS 客戶名稱,
    so.sales_date AS 銷售日期,
    p.product_code AS 商品編號,
    p.product_name AS 商品名稱,
    soi.quantity AS 銷售數量,
    soi.sales_price AS 售價,
    soi.subtotal AS 小計,
    so.total_amount AS 銷售單總金額
    
FROM sales_order so
INNER JOIN customer c ON so.customer_id = c.customer_id
INNER JOIN sales_order_item soi ON so.sales_order_id = soi.sales_order_id
INNER JOIN product p ON soi.product_id = p.product_id
WHERE so.sales_date >= '2026-05-11'
ORDER BY so.total_amount ASC;
