-- 適用於尚未新增 stock_after 欄位的既有資料庫。舊紀錄保留 NULL。
USE inventory_db;

ALTER TABLE inventory_record
    ADD COLUMN stock_after INT NULL COMMENT '新增紀錄時異動後的庫存數量';

DELIMITER $$
CREATE TRIGGER trg_inventory_snapshot_before_insert
BEFORE INSERT ON inventory_record
FOR EACH ROW
BEGIN
    DECLARE current_quantity INT;
    SELECT quantity INTO current_quantity FROM product
    WHERE product_id = NEW.product_id FOR UPDATE;
    SET NEW.stock_after = current_quantity + NEW.change_quantity;
END$$
DELIMITER ;
