# Inventory Management Frontend

Simple static frontend for the FastAPI inventory backend.

## Run Backend First

```bash
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

## Open Frontend

You can open `frontend/index.html` directly in a browser.

Or run a static server from the project root:

```bash
cd frontend
python -m http.server 5500
```

Then open:

```text
http://127.0.0.1:5500
```

## Current Features

- Product list with keyword and category filters
- Customer and supplier lists with keyword search
- Inventory and low-stock lookup
- Inventory records lookup
- Purchase and sales order lists
- Report API viewer
