# 進銷存管理系統練習 Inventory Management System

這是一個以 MySQL 為核心的進銷存管理系統專案，模擬供應商、客戶、商品、採購、銷售與庫存異動流程。

專案起源於大型資料庫應用課程的資料庫設計練習，後續延伸為 FastAPI 後端、Swagger API 文件與測試紀錄，以及可操作的簡易網頁前端。

## 專案目標

- 設計符合進銷存情境的關聯式資料庫
- 使用主鍵、外鍵、`CHECK` 約束與 Trigger 維護資料完整性
- 透過採購與銷售明細處理一張單據包含多個商品的情境
- 使用庫存異動紀錄追蹤入庫、出庫與調整，避免庫存為負數
- 提供可操作的 RESTful API、Swagger 文件與簡易前端
- 建立一致的 API 回傳格式、中文錯誤訊息與測試紀錄

## 使用技術

- MySQL / MySQL Workbench
- SQL：DDL、DML、View、Index、Transaction、Trigger
- Python / FastAPI
- SQLAlchemy / PyMySQL / Pydantic
- HTML / CSS / JavaScript
- Swagger UI
- Git

## 資料表設計

本專案包含以下主要資料表：

- `supplier`：供應商資料
- `customer`：客戶資料
- `product`：商品與目前庫存資料
- `purchase_order`：採購單主檔
- `purchase_order_item`：採購單明細
- `sales_order`：銷售單主檔
- `sales_order_item`：銷售單明細
- `inventory_record`：庫存異動紀錄

採購單與商品、銷售單與商品皆為多對多關係，因此透過 `purchase_order_item` 與 `sales_order_item` 兩張明細表記錄單據與商品的關係。

### 資料庫 ER 圖

[![進銷存資料庫 ER 圖](docs/database-design/er-diagram.png)](docs/database-design/er-diagram.png)

點擊圖片可查看原圖。

ER 圖、正規化說明與 Index 查詢計畫比較位於 [docs/database-design](docs/database-design/README.md)。

## 系統流程與資料完整性

1. **採購流程**：建立採購單與明細，新增入庫紀錄；Trigger 自動更新庫存與訂單總額。
2. **銷售流程**：建立銷售單與明細，新增出庫紀錄；Trigger 在庫存不足時拒絕異動。
3. **訂單取消**：取消採購單時回沖庫存；取消銷售單時補回庫存。
4. **庫存查詢**：可查詢目前庫存、低庫存商品與完整庫存異動紀錄。
5. **報表查詢**：提供銷售統計、每月採購／銷售、熱銷商品、庫存總價值與低庫存報表。

## 專案結構

```text
inventory-management-system/
├── database/                      # MySQL schema、測試資料、View、Index、Transaction、Trigger
├── backend/                       # FastAPI 後端與 API 文件說明
├── frontend/                      # 簡易網頁前端
├── docs/
│   ├── api_test_cases.md          # Swagger API 測試紀錄
│   ├── database-design/           # ER 圖、正規化與 EXPLAIN 比較
└── README.md
```

## 快速開始

### 1. 建立資料庫

依照 [database/README.md](database/README.md) 的順序，在 MySQL Workbench 執行資料庫建置檔案。

### 2. 啟動後端

依照 [backend/README.md](backend/README.md) 建立虛擬環境、設定 `backend/.env` 的 MySQL 密碼，然後啟動 FastAPI。

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

啟動後可開啟：

- Swagger API 文件：`http://127.0.0.1:8000/docs`
- OpenAPI schema：`http://127.0.0.1:8000/api-schema.json`

### 3. 開啟前端

直接以瀏覽器開啟 `frontend/index.html`，或依照 [frontend/README.md](frontend/README.md) 啟動靜態網頁伺服器。

## API 與測試

後端提供商品、客戶、供應商、庫存、採購單、銷售單與報表 API。完整 API 清單請見 [backend/README.md](backend/README.md)。

API 採用統一回傳格式：

```json
{
  "success": true,
  "message": "操作成功訊息",
  "data": {}
}
```

已完成 Swagger UI 手動測試紀錄，包含基本查詢、篩選、CRUD、訂單流程、報表與錯誤處理；詳見 [docs/api_test_cases.md](docs/api_test_cases.md)。

## 專案狀態

目前已完成：

- MySQL 資料庫設計與資料完整性控制
- FastAPI 後端 API 與 Swagger 文件
- 統一回傳格式與中文錯誤處理
- API 測試紀錄
- 簡易前端操作介面

後續可延伸：登入與權限、分頁與排序、操作紀錄、Excel/PDF 匯出、Docker、資料分析或 AI 輔助庫存預測。

