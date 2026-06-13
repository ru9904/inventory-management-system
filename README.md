# 庫存管理資料庫 Inventory Management Database

這是一個以 MySQL 設計的庫存管理資料庫專案，模擬基本進銷存流程，包含供應商、客戶、商品、採購單、銷售單與庫存紀錄。

## 專案目標

本專案主要練習資料庫設計與 SQL 查詢，重點包含：

- 設計符合進銷存情境的資料表結構
- 使用主鍵、外鍵建立資料表關聯
- 透過採購與銷售明細處理一張單據多個商品的情況
- 使用 SQL 查詢分析庫存、採購與銷售資料
- 練習資料庫正規化與 ERD 設計

## 使用技術

- MySQL
- MySQL Workbench
- SQL
- ERD

## 資料表設計

本專案包含以下主要資料表：

- `supplier`：供應商資料
- `customer`：客戶資料
- `product`：商品資料
- `purchase_order`：採購單主檔
- `purchase_order_item`：採購單明細
- `sales_order`：銷售單主檔
- `sales_order_item`：銷售單明細
- `inventory_record`：庫存異動紀錄

## 檔案說明

```text
inventory-management-db/
├── README.md
├── schema.sql          # 建立資料表與關聯
├── insert_data.sql     # 測試資料
├── queries.sql         # 查詢範例
└── docs/
    └── erd.png         # ERD 圖


## 功能與查詢範例

目前包含以下 SQL 查詢練習：

查詢商品基本資料
查詢供應商與商品關係
查詢採購單與採購明細
查詢銷售單與銷售明細
查詢商品庫存異動紀錄
統計商品銷售數量
查詢低庫存商品
資料庫設計重點

### 本專案使用採購明細表與銷售明細表處理多對多關係：

一張採購單可以包含多個商品
一個商品也可以出現在多張採購單中
一張銷售單可以包含多個商品
一個商品也可以出現在多張銷售單中

### 因此使用中介明細表：

purchase_order_item
sales_order_item

來記錄單據與商品之間的關係。

### 專案狀態

目前為 SQL 資料庫設計練習版本，後續預計加入：

庫存自動更新邏輯
更多統計查詢
Python / FastAPI 後端 API
簡易前端或 Swagger API 測試介面
