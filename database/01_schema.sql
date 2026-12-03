-- 1. 建 DB（必加字元集）
CREATE DATABASE IF NOT EXISTS inventory_db
  CHARACTER SET utf8mb4 
  COLLATE utf8mb4_unicode_ci;
USE `inventory_db`;
SELECT DATABASE();

-- 2. 關閉 FK 檢查（讓 DROP 順序不影響）
SET FOREIGN_KEY_CHECKS=0;

-- 3. DROP 表（反序）
DROP TABLE IF EXISTS inventory_record;
DROP TABLE IF EXISTS sales_order_item;
DROP TABLE IF EXISTS purchase_order_item;
DROP TABLE IF EXISTS sales_order;
DROP TABLE IF EXISTS purchase_order;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS customer;
DROP TABLE IF EXISTS supplier;

-- 4. CREATE 表（正序，被參考先建）

-- 供應商、客戶、商品（被參考，先建）
CREATE TABLE supplier (
    supplier_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '供應商編號',
    supplier_name VARCHAR(50) NOT NULL COMMENT '供應商名稱',
    contact_person VARCHAR(50) NOT NULL COMMENT '聯絡人',
    phone VARCHAR(30) NOT NULL COMMENT '電話',
    email VARCHAR(100) COMMENT '電子信箱',
    city VARCHAR(30) COMMENT '城市',
    address VARCHAR(100) COMMENT '地址' ,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '建檔時間',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '供應商';


CREATE TABLE customer (
    customer_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '客戶編號',
    customer_name VARCHAR(50) NOT NULL COMMENT '客戶名稱',
    contact_person VARCHAR(50) NOT NULL COMMENT '聯絡人',
    phone VARCHAR(30) NOT NULL COMMENT '電話',
    email VARCHAR(100) COMMENT '電子信箱',
    city VARCHAR(30) COMMENT '城市',
    address VARCHAR(100) COMMENT '地址',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '建檔時間',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '客戶';


CREATE TABLE product (
    product_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '商品ID',
    product_code VARCHAR(50) UNIQUE NOT NULL COMMENT '商品編號',
    product_name VARCHAR(100) NOT NULL COMMENT '商品名稱',
    category ENUM('文具', '收納', '生活用品') NOT NULL COMMENT '商品類別',
    price DECIMAL(10,2) DEFAULT 0 NOT NULL COMMENT '單價',
    quantity INT DEFAULT 0 NOT NULL COMMENT '目前庫存數量：由庫存異動紀錄加總後更新',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '建檔時間',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間',
    CONSTRAINT chk_product_price_non_negative CHECK (price >= 0),
    CONSTRAINT chk_product_quantity_non_negative CHECK (quantity >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '商品';


-- 採購單、銷售單（有 FK，後建）
CREATE TABLE purchase_order (
    purchase_order_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '採購單編號',
    supplier_id BIGINT NOT NULL COMMENT '供應商編號',
    purchase_date DATETIME NOT NULL COMMENT '採購日期',
    total_amount DECIMAL(10,2) DEFAULT 0  NOT NULL COMMENT '總金額',
    status ENUM('待處理', '已完成', '已取消') DEFAULT '待處理' NOT NULL COMMENT '採購單狀態',
    payment_method ENUM('現金', '信用卡', '轉帳') NOT NULL COMMENT '付款方式',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '建檔時間',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間',
    CONSTRAINT chk_purchase_order_total_non_negative CHECK (total_amount >= 0),
    
     CONSTRAINT fk_purchase_order_supplier
        FOREIGN KEY (supplier_id) REFERENCES supplier(supplier_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '採購單';


CREATE TABLE sales_order (
    sales_order_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '銷售單編號',
    customer_id BIGINT NOT NULL COMMENT '客戶編號',
    sales_date DATETIME NOT NULL COMMENT '銷售日期',
    total_amount DECIMAL(10,2) DEFAULT 0  NOT NULL COMMENT '總金額',
    status ENUM('待處理', '已完成', '已取消') DEFAULT '待處理' NOT NULL COMMENT '銷售單狀態',
    payment_method ENUM('現金', '信用卡', '轉帳') NOT NULL COMMENT '付款方式',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '建檔時間',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最後更新時間',
    CONSTRAINT chk_sales_order_total_non_negative CHECK (total_amount >= 0),
    
    CONSTRAINT fk_sales_order_customer
        FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '銷售單';


-- 採購單明細、銷售單明細 (多對多，要拆中間表)
CREATE TABLE purchase_order_item (
    purchase_order_item_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '採購單明細編號',
    purchase_order_id BIGINT NOT NULL COMMENT '採購單編號',
    product_id BIGINT NOT NULL COMMENT '商品ID',
    quantity INT NOT NULL COMMENT '數量',
    purchase_price DECIMAL(10,2) NOT NULL COMMENT '進價',
    subtotal DECIMAL(10,2)
        GENERATED ALWAYS AS (quantity * purchase_price) STORED
        COMMENT '單筆明細小計：數量 * 進價',
    CONSTRAINT chk_purchase_item_quantity_positive CHECK (quantity > 0),
    CONSTRAINT chk_purchase_item_price_non_negative CHECK (purchase_price >= 0),
    
    CONSTRAINT fk_purchase_item_order
        FOREIGN KEY (purchase_order_id) REFERENCES purchase_order(purchase_order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_purchase_item_product
        FOREIGN KEY (product_id) REFERENCES product(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '採購單明細';


CREATE TABLE sales_order_item (
    sales_order_item_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '銷售明細編號',
    sales_order_id BIGINT NOT NULL COMMENT '銷售單編號',
    product_id BIGINT NOT NULL COMMENT '商品ID',
    quantity INT NOT NULL COMMENT '數量',
    sales_price DECIMAL(10,2) NOT NULL COMMENT '售價',
    subtotal DECIMAL(10,2)
        GENERATED ALWAYS AS (quantity * sales_price) STORED
        COMMENT '單筆明細小計：數量 * 售價',
    CONSTRAINT chk_sales_item_quantity_positive CHECK (quantity > 0),
    CONSTRAINT chk_sales_item_price_non_negative CHECK (sales_price >= 0),

     CONSTRAINT fk_sales_item_order
        FOREIGN KEY (sales_order_id) REFERENCES sales_order(sales_order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_sales_item_product
        FOREIGN KEY (product_id) REFERENCES product(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '銷售單明細';


-- 庫存異動表（交易紀錄表，用於追蹤商品庫存變動）
CREATE TABLE inventory_record (
    inventory_record_id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '異動編號',
    product_id BIGINT NOT NULL COMMENT '商品ID',
    record_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '紀錄時間',
    change_type ENUM('入庫', '出庫', '調整') NOT NULL COMMENT '異動類型',
    change_quantity INT NOT NULL COMMENT '本次異動數量：入庫為正數，出庫為負數',
    stock_after INT NULL COMMENT '新增紀錄時異動後的庫存數量',
    CONSTRAINT chk_inventory_record_quantity_not_zero CHECK (change_quantity <> 0),
    

    CONSTRAINT fk_inventory_record_product
        FOREIGN KEY (product_id) REFERENCES product(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT '庫存紀錄';


-- 5. 恢復 FK 檢查
SET FOREIGN_KEY_CHECKS=1;
