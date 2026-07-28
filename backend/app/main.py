from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.errors import http_exception_handler, validation_exception_handler
from app.routers import customers, inventory, orders, products, reports, suppliers

app = FastAPI(
    title="Inventory Management API",
    version="0.1.0",
    description="Backend API for the inventory management database project.",
    openapi_url="/api-schema.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)

app.include_router(products.router)
app.include_router(customers.router)
app.include_router(suppliers.router)
app.include_router(inventory.router)
app.include_router(orders.router)
app.include_router(reports.router)


@app.get("/")
def home() -> dict:
    return {
        "success": True,
        "message": "Inventory Management API is running",
        "data": None,
    }


@app.get("/health")
def health() -> dict:
    return {
        "success": True,
        "message": "API health check passed",
        "data": {"status": "ok"},
    }
