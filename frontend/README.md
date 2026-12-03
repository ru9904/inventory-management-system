# 簡易進銷存管理系統前端

供 FastAPI 進銷存後端使用的簡易靜態網頁前端。

## 先啟動後端

```bash
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

後端網址：

```text
http://127.0.0.1:8000
```

## 開啟前端

可以直接使用瀏覽器開啟 `frontend/index.html`。

也可以在專案根目錄執行以下指令，啟動靜態網頁伺服器：

```bash
cd frontend
python -m http.server 5500
```

接著開啟：

```text
http://127.0.0.1:5500
```

## 目前功能

- 商品清單及關鍵字、類別篩選
- 客戶與供應商清單及關鍵字搜尋
- 目前庫存與低庫存查詢
- 庫存異動紀錄查詢
- 採購單與銷售單清單查詢
- 報表查詢
