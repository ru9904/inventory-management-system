# 資料庫執行指南

此資料夾包含進銷存系統的 MySQL 資料庫實作。

## 檔案說明

| 檔案 | 用途 |
|---|---|
| `01_schema.sql` | 建立 `inventory_db`、資料表、外鍵與 `CHECK` 約束。此檔會重新建立資料表。 |
| `02_seed_data.sql` | 匯入供應商、客戶、商品與展示用測試資料。 |
| `03_views.sql` | 建立常用查詢的 View。 |
| `04_indexes.sql` | 建立 Index，並包含查詢計畫比較內容。 |
| `05_transaction_demo.sql` | 銷售交易示範；只在需要展示交易時執行。 |
| `06_triggers.sql` | 建立訂單總額與庫存控管 Trigger。 |

## 初始建置順序

請在 MySQL Workbench 依下列順序執行：

```text
01_schema.sql
02_seed_data.sql
03_views.sql
04_indexes.sql
06_triggers.sql
```

`05_transaction_demo.sql` 是獨立的展示腳本，會異動資料；乾淨建置資料庫時不需要執行它。

## 注意事項

- `01_schema.sql` 會刪除並重新建立專案資料表，執行前請確認不需要保留現有測試資料。
- `06_triggers.sql` 會防止庫存異動後變成負數。
- 後端從 `backend/.env` 讀取資料庫連線設定；此檔案已排除於 Git 之外。
