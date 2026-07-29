# Inventory Management Backend

FastAPI backend for the inventory management database project.

## Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your MySQL password.

## Run

```bash
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open:

- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs

## Response Format

Success:

```json
{
  "success": true,
  "message": "查詢成功",
  "data": {}
}
```

Error:

```json
{
  "success": false,
  "message": "錯誤訊息",
  "data": null
}
```

## Main APIs

- `GET /products` - 查詢商品清單，可用 `keyword`、`category` 篩選
- `GET /products/{product_id}` - 查詢單一商品
- `POST /products` - 新增商品
- `PUT /products/{product_id}` - 修改商品
- `DELETE /products/{product_id}` - 刪除商品
- `GET /customers` - 查詢客戶清單，可用 `keyword` 篩選
- `GET /customers/{customer_id}` - 查詢單一客戶
- `POST /customers` - 新增客戶
- `PUT /customers/{customer_id}` - 修改客戶
- `DELETE /customers/{customer_id}` - 刪除客戶
- `GET /suppliers` - 查詢供應商清單，可用 `keyword` 篩選
- `GET /suppliers/{supplier_id}` - 查詢單一供應商
- `POST /suppliers` - 新增供應商
- `PUT /suppliers/{supplier_id}` - 修改供應商
- `DELETE /suppliers/{supplier_id}` - 刪除供應商
- `GET /inventory` - 查詢目前庫存
- `GET /inventory/records` - 查詢庫存異動紀錄，可用 `product_id`、`change_type`、`start_date`、`end_date` 篩選
- `GET /inventory/records/{inventory_record_id}` - 查詢單一庫存異動紀錄
- `GET /inventory/low-stock` - 查詢低庫存商品
- `POST /inventory/adjustments` - 新增庫存調整紀錄
- `GET /purchase-orders` - 查詢採購單清單，可用 `supplier_id`、`status`、`start_date`、`end_date` 篩選
- `GET /purchase-orders/{purchase_order_id}` - 查詢單一採購單
- `POST /purchase-orders` - 建立採購單
- `PATCH /purchase-orders/{purchase_order_id}/status` - 更新採購單狀態
- `PATCH /purchase-orders/{purchase_order_id}/cancel` - 取消採購單並回沖庫存
- `GET /sales-orders` - 查詢銷售單清單，可用 `customer_id`、`status`、`start_date`、`end_date` 篩選
- `GET /sales-orders/{sales_order_id}` - 查詢單一銷售單
- `POST /sales-orders` - 建立銷售單
- `PATCH /sales-orders/{sales_order_id}/status` - 更新銷售單狀態
- `PATCH /sales-orders/{sales_order_id}/cancel` - 取消銷售單並補回庫存
- `GET /reports/sales-summary` - 查詢商品銷售統計
- `GET /reports/monthly-sales` - 查詢每月銷售金額
- `GET /reports/monthly-purchases` - 查詢每月採購金額
- `GET /reports/top-sales-products` - 查詢熱銷商品排行，可用 `limit` 控制筆數
- `GET /reports/inventory-value` - 查詢庫存商品數、總數量與庫存總價值
- `GET /reports/low-stock` - 查詢低庫存報表，可用 `threshold` 調整門檻
