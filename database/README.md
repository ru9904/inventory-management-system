# 資料庫執行指南

此資料夾包含進銷存系統的 MySQL 資料庫實作。

## 檔案說明

| 檔案 | 用途 |
|---|---|
| `01_schema.sql` | 建立 `inventory_db`、資料表、外鍵與 `CHECK` 約束。此檔會重新建立資料表。 |
| `02_triggers.sql` | 建立訂單總額與庫存控管 Trigger。 |
| `03_seed_data.sql` | 匯入供應商、客戶、商品與展示用測試資料。 |
| `04_views.sql` | 建立常用查詢的 View。 |
| `05_indexes.sql` | 建立 Index，並包含查詢計畫比較內容。 |
| `06_transaction_demo.sql` | 銷售交易示範；只在需要展示交易時執行。 |

## 初始建置順序

請在同一個 MySQL Workbench 連線中依編號執行：

```text
01_schema.sql
02_triggers.sql
03_seed_data.sql
04_views.sql
05_indexes.sql
```

匯入測試資料前需先建立 Trigger，訂單總金額和商品庫存才會更新。

`06_transaction_demo.sql` 是獨立的展示腳本，會異動資料；乾淨建置資料庫時不需要執行它。

## 注意事項

- `01_schema.sql` 會刪除並重新建立專案資料表，執行前請確認不需要保留現有測試資料。
- `02_triggers.sql` 會防止庫存異動後變成負數。
- 新增的庫存異動會記錄當次異動後庫存；升級前的舊紀錄顯示「未記錄」。
- 既有資料庫若尚未有 `stock_after` 欄位，可使用 `migrations/001_inventory_stock_after.sql` 升級一次；新建資料庫不需要執行此升級檔。
- 此順序適用於全新建置；建立 Trigger 不會回頭更新先前匯入的資料。現有資料若不一致，需另外檢查及修正，請勿直接重新執行建表或測試資料腳本。
- 後端從 `backend/.env` 讀取資料庫連線設定；此檔案已排除於 Git 之外。
