from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.responses import success_response
from app.schemas import (
    ApiResponse,
    InventoryValueReportResponse,
    LowStockReportResponse,
    MonthlyPurchaseReportResponse,
    MonthlySalesReportResponse,
    SalesSummaryReportResponse,
    TopSalesProductReportResponse,
)

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales-summary", response_model=ApiResponse[list[SalesSummaryReportResponse]])
def sales_summary(db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT p.product_id, p.product_code, p.product_name, p.category,
                       COALESCE(SUM(soi.quantity), 0) AS sales_quantity,
                       COALESCE(SUM(soi.subtotal), 0) AS sales_amount
                FROM product p
                LEFT JOIN (
                    SELECT item.product_id, item.quantity, item.subtotal
                    FROM sales_order_item item
                    INNER JOIN sales_order so ON so.sales_order_id = item.sales_order_id
                    WHERE so.status <> '已取消'
                ) soi ON soi.product_id = p.product_id
                GROUP BY p.product_id, p.product_code, p.product_name, p.category
                ORDER BY sales_amount DESC, p.product_id ASC
                """
            )
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢商品銷售統計失敗，請稍後再試") from exc
    return success_response("查詢商品銷售統計成功", [dict(row) for row in rows])


@router.get("/monthly-sales", response_model=ApiResponse[list[MonthlySalesReportResponse]])
def monthly_sales(db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT DATE_FORMAT(sales_date, '%Y-%m') AS sales_month,
                       COUNT(*) AS order_count,
                       SUM(total_amount) AS total_amount
                FROM sales_order
                WHERE status <> '已取消'
                GROUP BY DATE_FORMAT(sales_date, '%Y-%m')
                ORDER BY sales_month
                """
            )
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢每月銷售統計失敗，請稍後再試") from exc
    return success_response("查詢每月銷售統計成功", [dict(row) for row in rows])


@router.get("/monthly-purchases", response_model=ApiResponse[list[MonthlyPurchaseReportResponse]])
def monthly_purchases(db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT DATE_FORMAT(purchase_date, '%Y-%m') AS purchase_month,
                       COUNT(*) AS order_count,
                       SUM(total_amount) AS total_amount
                FROM purchase_order
                WHERE status <> '已取消'
                GROUP BY DATE_FORMAT(purchase_date, '%Y-%m')
                ORDER BY purchase_month
                """
            )
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢每月採購統計失敗，請稍後再試") from exc
    return success_response("查詢每月採購統計成功", [dict(row) for row in rows])


@router.get("/top-sales-products", response_model=ApiResponse[list[TopSalesProductReportResponse]])
def top_sales_products(limit: int = 10, db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT p.product_id, p.product_code, p.product_name, p.category,
                       COALESCE(SUM(soi.quantity), 0) AS sales_quantity,
                       COALESCE(SUM(soi.subtotal), 0) AS sales_amount
                FROM product p
                INNER JOIN sales_order_item soi ON soi.product_id = p.product_id
                INNER JOIN sales_order so ON so.sales_order_id = soi.sales_order_id
                WHERE so.status <> '已取消'
                GROUP BY p.product_id, p.product_code, p.product_name, p.category
                ORDER BY sales_quantity DESC, sales_amount DESC, p.product_id ASC
                LIMIT :limit
                """
            ),
            {"limit": limit},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢熱銷商品排行失敗，請稍後再試") from exc
    return success_response("查詢熱銷商品排行成功", [dict(row) for row in rows])


@router.get("/inventory-value", response_model=ApiResponse[InventoryValueReportResponse])
def inventory_value(db: Session = Depends(get_db)) -> dict:
    try:
        row = db.execute(
            text(
                """
                SELECT COUNT(*) AS product_count,
                       COALESCE(SUM(quantity), 0) AS total_quantity,
                       COALESCE(SUM(quantity * price), 0) AS total_value
                FROM product
                """
            )
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢庫存總價值失敗，請稍後再試") from exc
    return success_response("查詢庫存總價值成功", dict(row))


@router.get("/low-stock", response_model=ApiResponse[list[LowStockReportResponse]])
def low_stock_report(threshold: int = 30, db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT product_id, product_code, product_name, category, quantity
                FROM product
                WHERE quantity <= :threshold
                ORDER BY quantity ASC, product_id ASC
                """
            ),
            {"threshold": threshold},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢低庫存報表失敗，請稍後再試") from exc
    return success_response("查詢低庫存報表成功", [dict(row) for row in rows])
