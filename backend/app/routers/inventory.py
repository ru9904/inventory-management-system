from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import database_error_message
from app.responses import success_response
from app.schemas import (
    ApiResponse,
    InventoryAdjustmentCreate,
    InventoryAdjustmentResponse,
    InventoryRecordResponse,
    InventoryResponse,
    LowStockResponse,
)

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("", response_model=ApiResponse[list[InventoryResponse]])
def list_inventory(db: Session = Depends(get_db)) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT product_id, product_code, product_name, category, price,
                       quantity,
                       CASE
                           WHEN quantity = 0 THEN '無庫存'
                           WHEN quantity <= 20 THEN '低庫存'
                           ELSE '庫存正常'
                       END AS stock_status
                FROM product
                ORDER BY product_id
                """
            )
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢庫存失敗，請稍後再試") from exc
    return success_response("查詢庫存成功", [dict(row) for row in rows])


@router.get("/records", response_model=ApiResponse[list[InventoryRecordResponse]])
def list_inventory_records(
    product_id: int | None = None,
    change_type: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT ir.inventory_record_id, ir.product_id, p.product_code,
                       p.product_name, ir.record_time, ir.change_type,
                       ir.change_quantity, ir.stock_after
                FROM inventory_record ir
                INNER JOIN product p ON p.product_id = ir.product_id
                WHERE (:product_id IS NULL OR ir.product_id = :product_id)
                  AND (:change_type IS NULL OR ir.change_type = :change_type)
                  AND (:start_date IS NULL OR ir.record_time >= :start_date)
                  AND (:end_date IS NULL OR ir.record_time < DATE_ADD(:end_date, INTERVAL 1 DAY))
                ORDER BY ir.record_time DESC, ir.inventory_record_id DESC
                """
            ),
            {
                "product_id": product_id,
                "change_type": change_type,
                "start_date": start_date,
                "end_date": end_date,
            },
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢庫存異動紀錄失敗，請稍後再試") from exc
    return success_response("查詢庫存異動紀錄成功", [dict(row) for row in rows])


def _get_inventory_record(inventory_record_id: int, db: Session) -> dict:
    try:
        row = db.execute(
            text(
                """
                SELECT ir.inventory_record_id, ir.product_id, p.product_code,
                       p.product_name, ir.record_time, ir.change_type,
                       ir.change_quantity, ir.stock_after
                FROM inventory_record ir
                INNER JOIN product p ON p.product_id = ir.product_id
                WHERE ir.inventory_record_id = :inventory_record_id
                """
            ),
            {"inventory_record_id": inventory_record_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢庫存異動紀錄失敗，請稍後再試") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="找不到指定庫存異動紀錄")
    return dict(row)


@router.get("/records/{inventory_record_id}", response_model=ApiResponse[InventoryRecordResponse])
def get_inventory_record(
    inventory_record_id: int,
    db: Session = Depends(get_db),
) -> dict:
    return success_response(
        "查詢庫存異動紀錄成功",
        _get_inventory_record(inventory_record_id, db),
    )


@router.get("/low-stock", response_model=ApiResponse[list[LowStockResponse]])
def list_low_stock(threshold: int = 30, db: Session = Depends(get_db)) -> dict:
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
        raise HTTPException(status_code=500, detail="系統錯誤，查詢低庫存商品失敗，請稍後再試") from exc
    return success_response("查詢低庫存商品成功", [dict(row) for row in rows])


@router.post(
    "/adjustments",
    response_model=ApiResponse[InventoryAdjustmentResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_inventory_adjustment(
    payload: InventoryAdjustmentCreate,
    db: Session = Depends(get_db),
) -> dict:
    try:
        result = db.execute(
            text(
                """
                INSERT INTO inventory_record
                    (product_id, record_time, change_type, change_quantity)
                VALUES
                    (:product_id, NOW(), :change_type, :change_quantity)
                """
            ),
            payload.model_dump(),
        )
        db.commit()
        row = db.execute(
            text(
                """
                SELECT inventory_record_id, product_id, record_time,
                       change_type, change_quantity
                FROM inventory_record
                WHERE inventory_record_id = :inventory_record_id
                """
            ),
            {"inventory_record_id": result.lastrowid},
        ).mappings().first()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "庫存調整失敗，請確認商品是否存在、異動數量是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，庫存調整失敗，請稍後再試") from exc

    return success_response("庫存調整成功", dict(row))
