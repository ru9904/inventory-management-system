# API 測試紀錄

## 測試環境

| 項目 | 內容 |
|---|---|
| 測試日期 |  |
| 測試人員 |  |
| 後端網址 | `http://127.0.0.1:8000` |
| API 文件 | `http://127.0.0.1:8000/docs` |
| 資料庫 | `inventory_db` |
| 測試工具 | Swagger UI |

## 測試結果總覽

| 分類 | 測試項目數 | 通過 | 失敗 | 備註 |
|---|---:|---:|---:|---|
| 基本查詢 |  |  |  |  |
| 篩選查詢 |  |  |  |  |
| 新增資料 |  |  |  |  |
| 修改資料 |  |  |  |  |
| 刪除資料 |  |  |  |  |
| 訂單流程 |  |  |  |  |
| 庫存異動 |  |  |  |  |
| 報表 API |  |  |  |  |
| 錯誤處理 |  |  |  |  |

## 測試案例

| 編號 | 測試日期 | 分類 | API | 測試目的 | 輸入資料 / Query | 預期結果 | 實際結果 | 狀態 | 備註 |
|---|---|---|---|---|---|---|---|---|---|
| T001 |  | 基本查詢 | `GET /products` | 查詢商品清單 | 無 | 回傳 `200`，取得商品列表 |  |  |  |
| T002 |  | 基本查詢 | `GET /customers` | 查詢客戶清單 | 無 | 回傳 `200`，取得客戶列表 |  |  |  |
| T003 |  | 基本查詢 | `GET /suppliers` | 查詢供應商清單 | 無 | 回傳 `200`，取得供應商列表 |  |  |  |
| T004 |  | 基本查詢 | `GET /inventory` | 查詢目前庫存 | 無 | 回傳 `200`，取得庫存列表 |  |  |  |
| T005 |  | 基本查詢 | `GET /inventory/records` | 查詢庫存異動紀錄 | 無 | 回傳 `200`，取得庫存異動紀錄 |  |  |  |
| T006 |  | 篩選查詢 | `GET /products` | 商品關鍵字搜尋 | `keyword=筆` | 回傳 `200`，商品資料符合關鍵字 |  |  |  |
| T007 |  | 篩選查詢 | `GET /products` | 商品分類篩選 | `category=文具` | 回傳 `200`，商品分類皆為文具 |  |  |  |
| T008 |  | 篩選查詢 | `GET /customers` | 客戶關鍵字搜尋 | `keyword=台北` | 回傳 `200`，客戶資料符合關鍵字 |  |  |  |
| T009 |  | 篩選查詢 | `GET /suppliers` | 供應商關鍵字搜尋 | `keyword=文具` | 回傳 `200`，供應商資料符合關鍵字 |  |  |  |
| T010 |  | 篩選查詢 | `GET /inventory/records` | 依商品查詢庫存紀錄 | `product_id=1` | 回傳 `200`，紀錄皆為指定商品 |  |  |  |
| T011 |  | 篩選查詢 | `GET /inventory/records` | 依異動類型查詢庫存紀錄 | `change_type=出庫` | 回傳 `200`，紀錄皆為出庫 |  |  |  |
| T012 |  | 篩選查詢 | `GET /inventory/records` | 依日期區間查詢庫存紀錄 | `start_date=2026-05-01&end_date=2026-05-31` | 回傳 `200`，紀錄皆在指定日期區間 |  |  |  |
| T013 |  | 新增資料 | `POST /products` | 新增商品 | JSON body | 回傳 `201`，商品成功新增 |  |  |  |
| T014 |  | 修改資料 | `PUT /products/{product_id}` | 修改商品資料 | JSON body | 回傳 `200`，商品資料成功更新 |  |  |  |
| T015 |  | 刪除資料 | `DELETE /products/{product_id}` | 刪除無關聯商品 | Path parameter | 回傳 `204`，商品成功刪除 |  |  |  |
| T016 |  | 訂單流程 | `POST /purchase-orders` | 建立採購單 | JSON body | 回傳 `201`，採購單建立成功，庫存增加 |  |  |  |
| T017 |  | 訂單流程 | `POST /sales-orders` | 建立銷售單 | JSON body | 回傳 `201`，銷售單建立成功，庫存減少 |  |  |  |
| T018 |  | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/status` | 更新採購單狀態 | `{"status": "已完成"}` | 回傳 `200`，狀態更新成功 |  |  |  |
| T019 |  | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/status` | 更新銷售單狀態 | `{"status": "已完成"}` | 回傳 `200`，狀態更新成功 |  |  |  |
| T020 |  | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/cancel` | 取消採購單 | Path parameter | 回傳 `200`，狀態為已取消，庫存回沖 |  |  |  |
| T021 |  | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/cancel` | 取消銷售單 | Path parameter | 回傳 `200`，狀態為已取消，庫存補回 |  |  |  |
| T022 |  | 報表 API | `GET /reports/sales-summary` | 查詢商品銷售統計 | 無 | 回傳 `200`，取得商品銷售統計 |  |  |  |
| T023 |  | 報表 API | `GET /reports/monthly-sales` | 查詢每月銷售金額 | 無 | 回傳 `200`，取得每月銷售統計 |  |  |  |
| T024 |  | 報表 API | `GET /reports/monthly-purchases` | 查詢每月進貨金額 | 無 | 回傳 `200`，取得每月採購統計 |  |  |  |
| T025 |  | 報表 API | `GET /reports/top-sales-products` | 查詢熱銷商品排行 | `limit=10` | 回傳 `200`，取得熱銷商品排行 |  |  |  |
| T026 |  | 報表 API | `GET /reports/inventory-value` | 查詢庫存總價值 | 無 | 回傳 `200`，取得庫存總數量與總價值 |  |  |  |
| T027 |  | 報表 API | `GET /reports/low-stock` | 查詢低庫存報表 | `threshold=30` | 回傳 `200`，商品庫存皆低於或等於門檻 |  |  |  |
| T028 |  | 錯誤處理 | `GET /products/{product_id}` | 查詢不存在商品 | 不存在的 `product_id` | 回傳 `404`，顯示找不到指定商品 |  |  |  |
| T029 |  | 錯誤處理 | `POST /products` | 新增重複商品編號 | 重複 `product_code` | 回傳 `400`，顯示商品編號已存在 |  |  |  |
| T030 |  | 錯誤處理 | `POST /sales-orders` | 建立庫存不足銷售單 | 數量大於目前庫存 | 回傳 `400`，顯示庫存不足或資料不符合規則 |  |  |  |
| T031 |  | 錯誤處理 | `PATCH /purchase-orders/{purchase_order_id}/status` | 已完成採購單改回待處理 | `{"status": "待處理"}` | 回傳 `400`，顯示已完成採購單不可改回待處理 |  |  |  |
| T032 |  | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已完成銷售單改回待處理 | `{"status": "待處理"}` | 回傳 `400`，顯示已完成銷售單不可改回待處理 |  |  |  |
| T033 |  | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已取消訂單再次修改狀態 | `{"status": "已完成"}` | 回傳 `400`，顯示已取消訂單不可再變更狀態 |  |  |  |

## 測試備註

| 日期 | 編號 | 問題描述 | 處理方式 | 是否已解決 |
|---|---|---|---|---|
|  |  |  |  |  |
