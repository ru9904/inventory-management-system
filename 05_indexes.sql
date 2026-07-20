-- 05_indexes.sql

USE `inventory_db`;

EXPLAIN SELECT * FROM product WHERE category = '文具' ORDER BY price DESC;

CREATE INDEX 商品分類價格_索引 ON product(category, price);

EXPLAIN SELECT * FROM product WHERE category = '文具' ORDER BY price DESC;