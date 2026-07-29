# API 測試紀錄

## 測試環境

| 項目 | 內容 |
|---|---|
| 測試人員 |  |
| 測試日期 |  |
| 後端網址 | `http://127.0.0.1:8000` |
| API 文件 | `http://127.0.0.1:8000/docs` |
| 資料庫 | `inventory_db` |
| 測試工具 | Swagger UI |

## 統一回傳格式

成功時：

```json
{
  "success": true,
  "message": "查詢成功",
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
| 基本查詢 |  |  |  |  |
| 篩選查詢 |  |  |  |  |
| 新增資料 |  |  |  |  |
| 修改資料 |  |  |  |  |
| 刪除資料 |  |  |  |  |
| 訂單流程 |  |  |  |  |
| 庫存紀錄 |  |  |  |  |
| 報表 API |  |  |  |  |
| 錯誤處理 |  |  |  |  |

## 測試案例

| 編號 | 測試日期 | 類型 | API | 測試目的 | 輸入資料 / Query | 預期結果 | 實際結果 | 狀態 | 備註 |
|---|---|---|---|---|---|---|---|---|---|
| T001 |  | 基本查詢 | `GET /products` | 查詢商品清單 | 無 | Code `200`，`success=true`，`data` 為商品陣列或 `[]` |  |  |  |
| T002 |  | 基本查詢 | `GET /customers` | 查詢客戶清單 | 無 | Code `200`，`success=true`，`data` 為客戶陣列或 `[]` |  |  |  |
| T003 |  | 基本查詢 | `GET /suppliers` | 查詢供應商清單 | 無 | Code `200`，`success=true`，`data` 為供應商陣列或 `[]` |  |  |  |
| T004 |  | 基本查詢 | `GET /inventory` | 查詢目前庫存 | 無 | Code `200`，`success=true`，`data` 為庫存陣列或 `[]` |  |  |  |
| T005 |  | 基本查詢 | `GET /inventory/records` | 查詢庫存異動紀錄 | 無 | Code `200`，`success=true`，`data` 為異動紀錄陣列或 `[]` |  |  |  |
| T006 |  | 篩選查詢 | `GET /products` | 商品關鍵字篩選 | `keyword=筆` | Code `200`，`data` 只包含符合關鍵字的商品 |  |  |  |
| T007 |  | 篩選查詢 | `GET /products` | 商品類別篩選 | `category=文具` | Code `200`，`data` 只包含文具類商品 |  |  |  |
| T008 |  | 篩選查詢 | `GET /customers` | 客戶關鍵字篩選 | `keyword=台北` | Code `200`，`data` 只包含符合條件的客戶 |  |  |  |
| T009 |  | 篩選查詢 | `GET /suppliers` | 供應商關鍵字篩選 | `keyword=文具` | Code `200`，`data` 只包含符合條件的供應商 |  |  |  |
| T010 |  | 篩選查詢 | `GET /inventory/records` | 依商品查詢庫存異動 | `product_id=1` | Code `200`，`data` 只包含該商品紀錄 |  |  |  |
| T011 |  | 篩選查詢 | `GET /inventory/records` | 依異動類型查詢 | `change_type=出庫` | Code `200`，`data` 只包含出庫紀錄 |  |  |  |
| T012 |  | 篩選查詢 | `GET /inventory/records` | 依日期區間查詢 | `start_date=2026-05-01&end_date=2026-05-31` | Code `200`，`data` 只包含區間內紀錄 |  |  |  |
| T012A |  | 基本查詢 | `GET /inventory/records/{inventory_record_id}` | 查詢單一庫存異動紀錄 | Path parameter | Code `200`，`success=true`，`data.inventory_record_id` 符合查詢 ID |  |  |  |
| T013 |  | 新增資料 | `POST /products` | 新增商品 | JSON body | Code `201`，`success=true`，`data.product_id` 有值 |  |  |  |
| T014 |  | 修改資料 | `PUT /products/{product_id}` | 修改商品資料 | JSON body | Code `200`，`success=true`，`data` 為修改後商品 |  |  |  |
| T015 |  | 刪除資料 | `DELETE /products/{product_id}` | 刪除可刪除商品 | Path parameter | Code `200`，`success=true`，`data=null` |  |  |  |
| T016 |  | 訂單流程 | `POST /purchase-orders` | 建立採購單 | JSON body | Code `201`，庫存增加，庫存紀錄新增入庫 |  |  |  |
| T017 |  | 訂單流程 | `POST /sales-orders` | 建立銷售單 | JSON body | Code `201`，庫存減少，庫存紀錄新增出庫 |  |  |  |
| T018 |  | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/status` | 更新採購單狀態 | `{"status": "已完成"}` | Code `200`，`data.status` 更新成功 |  |  |  |
| T019 |  | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/status` | 更新銷售單狀態 | `{"status": "已完成"}` | Code `200`，`data.status` 更新成功 |  |  |  |
| T020 |  | 訂單流程 | `PATCH /purchase-orders/{purchase_order_id}/cancel` | 取消採購單 | Path parameter | Code `200`，`data.status=已取消`，庫存回沖 |  |  |  |
| T021 |  | 訂單流程 | `PATCH /sales-orders/{sales_order_id}/cancel` | 取消銷售單 | Path parameter | Code `200`，`data.status=已取消`，庫存補回 |  |  |  |
| T022 |  | 報表 API | `GET /reports/sales-summary` | 商品銷售統計 | 無 | Code `200`，`success=true`，`data` 為報表陣列 |  |  |  |
| T023 |  | 報表 API | `GET /reports/monthly-sales` | 每月銷售金額 | 無 | Code `200`，`success=true`，`data` 為月份統計 |  |  |  |
| T024 |  | 報表 API | `GET /reports/monthly-purchases` | 每月採購金額 | 無 | Code `200`，`success=true`，`data` 為月份統計 |  |  |  |
| T025 |  | 報表 API | `GET /reports/top-sales-products` | 熱銷商品排行 | `limit=10` | Code `200`，`success=true`，`data` 為排行陣列 |  |  |  |
| T026 |  | 報表 API | `GET /reports/inventory-value` | 庫存總價值 | 無 | Code `200`，`success=true`，`data.total_value` 有值 |  |  |  |
| T027 |  | 報表 API | `GET /reports/low-stock` | 低庫存報表 | `threshold=30` | Code `200`，`success=true`，`data` 為低庫存陣列 |  |  |  |
| T028 |  | 錯誤處理 | `GET /products/{product_id}` | 查詢不存在商品 | 不存在的 `product_id` | Code `404`，`success=false`，`message` 為中文錯誤 |  |  |  |
| T029 |  | 錯誤處理 | `POST /products` | 新增重複商品編號 | 重複 `product_code` | Code `400`，`success=false`，`message` 為中文錯誤 |  |  |  |
| T030 |  | 錯誤處理 | `POST /sales-orders` | 庫存不足時建立銷售單 | 數量大於目前庫存 | Code `400`，`success=false`，`message` 提示庫存不足 |  |  |  |
| T031 |  | 錯誤處理 | `PATCH /purchase-orders/{purchase_order_id}/status` | 已完成採購單改回待處理 | `{"status": "待處理"}` | Code `400`，`success=false`，`message` 提示不可改回待處理 |  |  |  |
| T032 |  | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已完成銷售單改回待處理 | `{"status": "待處理"}` | Code `400`，`success=false`，`message` 提示不可改回待處理 |  |  |  |
| T033 |  | 錯誤處理 | `PATCH /sales-orders/{sales_order_id}/status` | 已取消銷售單再次變更 | `{"status": "已完成"}` | Code `400`，`success=false`，`message` 提示已取消不可變更 |  |  |  |

## 問題紀錄

| 日期 | 案例 | 問題描述 | 處理方式 | 是否解決 |
|---|---|---|---|---|
| 2026-07-26 | T005 | `GET /inventory/records` 回傳 500，MySQL 拒絕 root 登入 | 修改 `.env` 的 `DB_PASSWORD` 為正確密碼 | 是 |
