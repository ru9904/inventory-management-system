# API 測試紀錄

## 測試環境

| 項目 | 內容 |
|---|---|
| 測試人員 | ru9904 |
| 測試日期 | 2026-07-30 |
| 後端網址 | `http://127.0.0.1:8000` |
| API 文件 | `http://127.0.0.1:8000/docs` |
| 資料庫 | `inventory_db` |
| 測試工具 | Swagger UI |

## 統一回傳格式

成功時：

```json
{
  "success": true,
  "message": "操作成功訊息",
  "data": {}
}
```

失敗時：

```json
{
  "success": false,
  "message": "錯誤訊息",
  "data": null
}
```

測試時除了看 HTTP 狀態碼，也要確認回傳最外層有 `success`、`message`、`data`。

## 測試總覽

| 類型 | 測試日期 | 成功 | 失敗 | 備註 |
|---|---:|---:|---:|---|
| 基本查詢 | 2026-07-30 | 6 | 0 | 商品、客戶、供應商、庫存、庫存紀錄、單筆庫存紀錄查詢皆通過 |
| 篩選查詢 | 2026-07-30 | 7 | 0 | 商品、客戶、供應商、庫存紀錄篩選皆通過 |
| 新增資料 | 2026-07-30 | 1 | 0 | 商品新增通過 |
| 修改資料 | 2026-07-30 | 1 | 0 | 商品修改通過 |
| 刪除資料 | 2026-07-30 | 1 | 0 | 商品刪除通過 |
| 訂單流程 | 2026-07-30 | 6 | 0 | 採購單、銷售單建立、更新、取消皆通過 |
| 報表 API | 2026-07-30 | 6 | 0 | 銷售、採購、排行、庫存價值、低庫存報表皆通過 |
| 錯誤處理 | 2026-07-30 | 6 | 0 | 404、重複資料、庫存不足、訂單狀態錯誤皆通過 |

## 測試案例

| 編號 | 測試日期 | 類型 | API | 測試目的 | 輸入資料 / Query | 預期結果 | 實際結果 | 狀態 | 備註 |
|---|---|---|---|---|---|---|---|---|---|
| T001 | 2026-07-30 | 基本查詢 | `GET /products` | 查詢商品清單 | 無 | Code `200`，回傳成功格式，`data` 為商品陣列 | Code `200`，`success=true`，`data` 回傳商品清單，共 10 筆 | 通過 |
| T002 | 2026-07-30 | 基本查詢 | `GET /customers` | 查詢客戶清單 | 無 | Code `200`，回傳成功格式，`data` 為客戶陣列 | Code `200`，`success=true`，`data` 回傳客戶清單，共 5 筆 | 通過 |
| T003 | 2026-07-30 | 基本查詢 | `GET /suppliers` | 查詢供應商清單 | 無 | Code `200`，回傳成功格式，`data` 為供應商陣列 | Code `200`，`success=true`，`data` 回傳供應商清單，共 5 筆 | 通過 |
| T004 | 2026-07-30 | 基本查詢 | `GET /inventory` | 查詢目前庫存 | 無 | Code `200`，回傳成功格式，`data` 為庫存陣列 | Code `200`，`success=true`，`data` 回傳庫存，共 10 筆 | 通過 |
| T005 | 2026-07-30 | 基本查詢 | `GET /inventory/records` | 查詢庫存異動紀錄 | 無 | Code `200`，回傳成功格式，`data` 為庫存異動紀錄陣列 | Code `200`，`success=true`，`data` 回傳庫存異動紀錄，共 3 筆 | 通過 |
| T006 | 2026-07-30 | 篩選查詢 | `GET /products` | 商品關鍵字篩選 | `keyword=筆` | Code `200`，`data` 只包含符合關鍵字的商品 | Code `200`，`success=true`，`data` 回傳商品清單，共 2 筆 | 通過 |
| T007 | 2026-07-30 | 篩選查詢 | `GET /products` | 商品類別篩選 | `category=文具` | Code `200`，`data` 只包含文具類商品 | Code `200`，`success=true`，`data` 回傳商品清單，共 6 筆 | 通過 |
| T008 | 2026-07-30 | 篩選查詢 | `GET /customers` | 客戶關鍵字篩選 | `keyword=台北` | Code `200`，`data` 只包含符合條件的客戶 | Code `200`，`success=true`，`data` 回傳客戶清單，共 1 筆 | 通過 |
| T009 | 2026-07-30 | 篩選查詢 | `GET /suppliers` | 供應商關鍵字篩選 | `keyword=文具` | Code `200`，`data` 只包含符合條件的供應商 | Code `200`，`success=true`，`data` 回傳供應商清單，共 2 筆 | 通過 |
| T010 | 2026-07-30 | 篩選查詢 | `GET /inventory/records` | 依商品查詢庫存異動 | `product_id=1` | Code `200`，`data` 只包含該商品紀錄 | Code `200`，`success=true`，`data` 回傳庫存異動紀錄，共 3 筆 | 通過 |
| T011 | 2026-07-30 | 篩選查詢 | `GET /inventory/records` | 依異動類型查詢 | `change_type=出庫` | Code `200`，`data` 只包含出庫紀錄 | Code `200`，`success=true`，`data` 回傳庫存異動紀錄，共 17 筆 | 通過 |
| T012 | 2026-07-30 | 篩選查詢 | `GET /inventory/records` | 依日期區間查詢 | `start_date=2026-05-01&end_date=2026-05-31` | Code `200`，`data` 只包含區間內紀錄 | Code `200`，`success=true`，`data` 回傳庫存異動紀錄，共 26 筆 | 通過 |
| T012A | 2026-07-30 | 基本查詢 | `GET /inventory/records/{inventory_record_id}` | 查詢單一庫存異動紀錄 | Path parameter：`inventory_record_id=1` | Code `200`，`success=true`，`data.inventory_record_id` 符合查詢 ID | Code `200`，`success=true`，`data.inventory_record_id` 符合查詢 ID | 通過 |
| T013 | 2026-07-30 | 新增資料 | `POST /products` | 新增商品 | JSON body：`product_code=30` | Code `201`，`success=true`，`data.product_id` 有值 | Code `201`，`success=true`，新增商品 `product_id=11` | 通過 |
| T014 | 2026-07-30 | 修改資料 | `PUT /products/{product_id}` | 修改商品資料 | `product_id=11`，JSON body，修改名稱和價格 | Code `200`，`success=true`，`data` 為修改後商品 | Code `200`，`success=true`，`data.product_name=新測試商品`，`data.price=300.00` | 通過 |
| T015 | 2026-07-30 | 刪除資料 | `DELETE /products/{product_id}` | 刪除可刪除商品 | Path parameter：`product_id=11` | Code `200`，`success=true`，`data=null` | Code `200`，刪除成功，`data=null` | 通過 | 刪除測試商品`product_code=30` |
| T016 | 2026-07-30 | 訂單流程 | `POST /purchase-orders` | 建立採購單 | JSON body：`supplier_id=1`，商品 `1 x1`，price=500 | Code `201`，庫存增加，庫存紀錄新增入庫 | Code `201`，`success=true`，建立採購單 `purchase_order_id=8`，商品 `1` 入庫 1 | 通過 | 已確認庫存紀錄 |
| T017 | 2026-07-30 | 訂單流程 | `POST /sales-orders` | 建立銷售單 | JSON body：`customer_id=1`，商品 `5 x1`、`2 x1` | Code `201`，庫存減少，庫存紀錄新增出庫 | Code `201`，`success=true`，建立銷售單 `sales_order_id=12`，商品 `5`、`2` 各出庫 1 | 通過 | 已確認庫存紀錄新增出庫 |
| T018 | 2026-07-30 | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/status` | 更新採購單狀態 | `purchase_order_id=8`，`{"status": "已完成"}` | Code `200`，`data.status` 更新成功 | Code `200`，`success=true`，`data.purchase_order_id=8`，`data.status=已完成` | 通過 |
| T019 | 2026-07-30 | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/status` | 更新銷售單狀態 | `sales_order_id=12`，`{"status": "已完成"}` | Code `200`，`data.status` 更新成功 | Code `200`，`success=true`，`data.sales_order_id=12`，`data.status=已完成` | 通過 |
| T020 | 2026-07-30 | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/cancel` | 取消採購單 | Path parameter：`purchase_order_id=8` | Code `200`，`data.status=已取消`，庫存回沖 | Code `200`，`success=true`，`data.status=已取消` | 通過 | 商品 `1` 回沖 1 |
| T021 | 2026-07-30 | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/cancel` | 取消銷售單 | Path parameter：`sales_order_id=12` | Code `200`，`data.status=已取消`，庫存補回 | Code `200`，`success=true`，`data.status=已取消` | 通過 | 商品 `5`、`2` 各補回 1 |
| T022 | 2026-07-30 | 報表 API | `GET /reports/sales-summary` | 商品銷售統計 | 無 | Code `200`，`success=true`，`data` 為報表陣列 | Code `200`，`success=true`，`data` 回傳商品銷售統計，共 10 筆 | 通過 |
| T023 | 2026-07-30 | 報表 API | `GET /reports/monthly-sales` | 每月銷售金額 | 無 | Code `200`，`success=true`，`data` 為月份統計 | Code `200`，`success=true`，`data` 回傳每月銷售統計，共 2 筆 | 通過 |
| T024 | 2026-07-30 | 報表 API | `GET /reports/monthly-purchases` | 每月採購金額 | 無 | Code `200`，`success=true`，`data` 為月份統計 | Code `200`，`success=true`，`data` 回傳每月採購統計，共 2 筆 | 通過 |
| T025 | 2026-07-30 | 報表 API | `GET /reports/top-sales-products` | 熱銷商品排行 | `limit=10` | Code `200`，`success=true`，`data` 為排行陣列 | Code `200`，`success=true`，`data` 回傳熱銷商品排行，共 10 筆 | 通過 |
| T026 | 2026-07-30 | 報表 API | `GET /reports/inventory-value` | 庫存總價值 | 無 | Code `200`，`success=true`，`data.total_value` 有值 | Code `200`，`success=true`，`data.total_value=54054.00` | 通過 |
| T027 | 2026-07-30 | 報表 API | `GET /reports/low-stock` | 低庫存報表 | `threshold=30` | Code `200`，`success=true`，`data` 為低庫存陣列 | Code `200`，`success=true`，`data` 回傳低庫存報表，共 2 筆 | 通過 |
| T028 | 2026-07-30 | 錯誤處理 | `GET /products/{product_id}` | 查詢不存在商品 | 不存在的 `product_id=30` | Code `404`，`success=false`，`message` 為中文錯誤 | Code `404`，`success=false`，`message=找不到指定商品`，`data=null` | 通過 |
| T029 | 2026-07-30 | 錯誤處理 | `POST /products` | 新增重複商品編號 | 重複 `product_code=1` | Code `400`，`success=false`，`message` 為中文錯誤 | Code `400`，`success=false`，`message=資料已存在，請確認編號或唯一欄位是否重複`，`data=null` | 通過 |
| T030 | 2026-07-30 | 錯誤處理 | `POST /sales-orders` | 庫存不足時建立銷售單 | 數量大於目前庫存，`product_id=1`，`quantity=100` | Code `400`，`success=false`，`message` 提示庫存不足 | Code `400`，`success=false`，`message=庫存不足，無法完成這次操作`，`data=null` | 通過 | 原本回 500，修正錯誤處理後已通過 |
| T031 | 2026-07-30 | 錯誤處理 | `PATCH /purchase-orders/{purchase_order_id}/status` | 已完成採購單改回待處理 | `purchase_order_id=7`，`{"status": "待處理"}` | Code `400`，`success=false`，`message` 提示不可改回待處理 | Code `400`，`success=false`，`message=已完成的採購單不可改回待處理` | 通過 |
| T032 | 2026-07-30 | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已完成銷售單改回待處理 | `sales_order_id=10`，`{"status": "待處理"}` | Code `400`，`success=false`，`message` 提示不可改回待處理 | Code `400`，`success=false`，`message=已完成的銷售單不可改回待處理` | 通過 |
| T033 | 2026-07-30 | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已取消銷售單再次變更 | `sales_order_id=12`，`{"status": "已完成"}` | Code `400`，`success=false`，`message` 提示已取消不可變更 | Code `400`，`success=false`，`message=已取消的銷售單不可再變更狀態` | 通過 |

## 問題紀錄

| 日期 | 案例 | 問題描述 | 處理方式 | 是否解決 |
|---|---|---|---|---|
| 2026-07-30 | T005 | `GET /inventory/records` 回傳 500，MySQL 拒絕 root 登入 | 修改 `.env` 的 `DB_PASSWORD` 為正確密碼 | 是 |
| 2026-07-30 | T030 | 庫存不足時建立銷售單，後端回傳 500 系統錯誤 | 新增資料庫業務錯誤判斷，庫存不足改回傳 `400` 與中文訊息 | 是 |