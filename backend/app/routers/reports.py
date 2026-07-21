from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import MonthlySalesReportResponse, SalesSummaryReportResponse

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales-summary", response_model=list[SalesSummaryReportResponse])
def sales_summary(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        text(
            """
            SELECT p.product_id, p.product_code, p.product_name, p.category,
                   COALESCE(SUM(soi.quantity), 0) AS sales_quantity,
                   COALESCE(SUM(soi.subtotal), 0) AS sales_amount
            FROM product p
            LEFT JOIN sales_order_item soi ON soi.product_id = p.product_id
            GROUP BY p.product_id, p.product_code, p.product_name, p.category
            ORDER BY sales_amount DESC, p.product_id ASC
            """
        )
    ).mappings()
    return [dict(row) for row in rows]


@router.get("/monthly-sales", response_model=list[MonthlySalesReportResponse])
def monthly_sales(db: Session = Depends(get_db)) -> list[dict]:
    rows = db.execute(
        text(
            """
            SELECT DATE_FORMAT(sales_date, '%Y-%m') AS sales_month,
                   COUNT(*) AS order_count,
                   SUM(total_amount) AS total_amount
            FROM sales_order
            GROUP BY DATE_FORMAT(sales_date, '%Y-%m')
            ORDER BY sales_month
            """
        )
    ).mappings()
    return [dict(row) for row in rows]
