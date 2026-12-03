DELIMITER $$

-- 採購單明細異動後，自動重算採購單總金額
DROP TRIGGER IF EXISTS trg_purchase_item_after_insert$$

CREATE TRIGGER trg_purchase_item_after_insert
AFTER INSERT ON purchase_order_item
FOR EACH ROW
BEGIN
    UPDATE purchase_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM purchase_order_item
        WHERE purchase_order_id = NEW.purchase_order_id
    )
    WHERE purchase_order_id = NEW.purchase_order_id;
END$$


DROP TRIGGER IF EXISTS trg_purchase_item_after_update$$

CREATE TRIGGER trg_purchase_item_after_update
AFTER UPDATE ON purchase_order_item
FOR EACH ROW
BEGIN
    UPDATE purchase_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM purchase_order_item
        WHERE purchase_order_id = OLD.purchase_order_id
    )
    WHERE purchase_order_id = OLD.purchase_order_id;

    IF OLD.purchase_order_id <> NEW.purchase_order_id THEN
        UPDATE purchase_order
        SET total_amount = (
            SELECT COALESCE(SUM(subtotal), 0)
            FROM purchase_order_item
            WHERE purchase_order_id = NEW.purchase_order_id
        )
        WHERE purchase_order_id = NEW.purchase_order_id;
    END IF;
END$$


DROP TRIGGER IF EXISTS trg_purchase_item_after_delete$$

CREATE TRIGGER trg_purchase_item_after_delete
AFTER DELETE ON purchase_order_item
FOR EACH ROW
BEGIN
    UPDATE purchase_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM purchase_order_item
        WHERE purchase_order_id = OLD.purchase_order_id
    )
    WHERE purchase_order_id = OLD.purchase_order_id;
END$$


-- 銷售單明細異動後，自動重算銷售單總金額
DROP TRIGGER IF EXISTS trg_sales_item_after_insert$$

CREATE TRIGGER trg_sales_item_after_insert
AFTER INSERT ON sales_order_item
FOR EACH ROW
BEGIN
    UPDATE sales_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM sales_order_item
        WHERE sales_order_id = NEW.sales_order_id
    )
    WHERE sales_order_id = NEW.sales_order_id;
END$$


DROP TRIGGER IF EXISTS trg_sales_item_after_update$$

CREATE TRIGGER trg_sales_item_after_update
AFTER UPDATE ON sales_order_item
FOR EACH ROW
BEGIN
    UPDATE sales_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM sales_order_item
        WHERE sales_order_id = OLD.sales_order_id
    )
    WHERE sales_order_id = OLD.sales_order_id;

    IF OLD.sales_order_id <> NEW.sales_order_id THEN
        UPDATE sales_order
        SET total_amount = (
            SELECT COALESCE(SUM(subtotal), 0)
            FROM sales_order_item
            WHERE sales_order_id = NEW.sales_order_id
        )
        WHERE sales_order_id = NEW.sales_order_id;
    END IF;
END$$


DROP TRIGGER IF EXISTS trg_sales_item_after_delete$$

CREATE TRIGGER trg_sales_item_after_delete
AFTER DELETE ON sales_order_item
FOR EACH ROW
BEGIN
    UPDATE sales_order
    SET total_amount = (
        SELECT COALESCE(SUM(subtotal), 0)
        FROM sales_order_item
        WHERE sales_order_id = OLD.sales_order_id
    )
    WHERE sales_order_id = OLD.sales_order_id;
END$$


-- 庫存異動前，先確認套用後不會變成負庫存
DROP TRIGGER IF EXISTS trg_inventory_snapshot_before_insert$$

CREATE TRIGGER trg_inventory_snapshot_before_insert
BEFORE INSERT ON inventory_record
FOR EACH ROW
BEGIN
    DECLARE current_quantity INT;
    SELECT quantity INTO current_quantity FROM product
    WHERE product_id = NEW.product_id FOR UPDATE;
    SET NEW.stock_after = current_quantity + NEW.change_quantity;
END$$

DROP TRIGGER IF EXISTS trg_inventory_before_insert$$

CREATE TRIGGER trg_inventory_before_insert
BEFORE INSERT ON inventory_record
FOR EACH ROW
BEGIN
    IF (
        SELECT quantity + NEW.change_quantity
        FROM product
        WHERE product_id = NEW.product_id
    ) < 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '庫存不足，異動後庫存不可為負數';
    END IF;
END$$


DROP TRIGGER IF EXISTS trg_inventory_before_update$$

CREATE TRIGGER trg_inventory_before_update
BEFORE UPDATE ON inventory_record
FOR EACH ROW
BEGIN
    IF OLD.product_id = NEW.product_id THEN
        IF (
            SELECT quantity - OLD.change_quantity + NEW.change_quantity
            FROM product
            WHERE product_id = NEW.product_id
        ) < 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = '庫存不足，異動後庫存不可為負數';
        END IF;
    ELSE
        IF (
            SELECT quantity - OLD.change_quantity
            FROM product
            WHERE product_id = OLD.product_id
        ) < 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = '庫存不足，異動後原商品庫存不可為負數';
        END IF;

        IF (
            SELECT quantity + NEW.change_quantity
            FROM product
            WHERE product_id = NEW.product_id
        ) < 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = '庫存不足，異動後新商品庫存不可為負數';
        END IF;
    END IF;
END$$


DROP TRIGGER IF EXISTS trg_inventory_before_delete$$

CREATE TRIGGER trg_inventory_before_delete
BEFORE DELETE ON inventory_record
FOR EACH ROW
BEGIN
    IF (
        SELECT quantity - OLD.change_quantity
        FROM product
        WHERE product_id = OLD.product_id
    ) < 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '刪除後庫存不可為負數';
    END IF;
END$$


-- 新增紀錄：套用新異動量
DROP TRIGGER IF EXISTS trg_inventory_after_insert$$

CREATE TRIGGER trg_inventory_after_insert
AFTER INSERT ON inventory_record
FOR EACH ROW
BEGIN
    UPDATE product
    SET quantity = quantity + NEW.change_quantity
    WHERE product_id = NEW.product_id;
END$$


-- 修改紀錄：先取消舊異動，再套用新異動
DROP TRIGGER IF EXISTS trg_inventory_after_update$$

CREATE TRIGGER trg_inventory_after_update
AFTER UPDATE ON inventory_record
FOR EACH ROW
BEGIN
    UPDATE product
    SET quantity = quantity - OLD.change_quantity
    WHERE product_id = OLD.product_id;

    UPDATE product
    SET quantity = quantity + NEW.change_quantity
    WHERE product_id = NEW.product_id;
END$$


-- 刪除紀錄：取消原本的異動
DROP TRIGGER IF EXISTS trg_inventory_after_delete$$

CREATE TRIGGER trg_inventory_after_delete
AFTER DELETE ON inventory_record
FOR EACH ROW
BEGIN
    UPDATE product
    SET quantity = quantity - OLD.change_quantity
    WHERE product_id = OLD.product_id;
END$$

DELIMITER ;
