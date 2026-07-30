from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import database_business_error_message, database_error_message
from app.responses import success_response
from app.schemas import (
    ApiResponse,
    OrderStatusUpdate,
    PurchaseOrderCreate,
    PurchaseOrderListResponse,
    PurchaseOrderResponse,
    SalesOrderCreate,
    SalesOrderListResponse,
    SalesOrderResponse,
)

router = APIRouter(tags=["orders"])


def raise_order_database_error(exc: SQLAlchemyError, fallback: str) -> None:
    message = database_business_error_message(exc)
    if message is not None:
        raise HTTPException(status_code=400, detail=message) from exc
    raise HTTPException(status_code=500, detail=fallback) from exc


def get_product_price(db: Session, product_id: int) -> Decimal:
    try:
        row = db.execute(
            text("SELECT price FROM product WHERE product_id = :product_id"),
            {"product_id": product_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢商品價格失敗，請稍後再試") from exc
    if row is None:
        raise HTTPException(status_code=404, detail=f"找不到商品 ID：{product_id}")
    return row["price"]


@router.get("/purchase-orders", response_model=ApiResponse[list[PurchaseOrderListResponse]])
def list_purchase_orders(
    supplier_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT po.purchase_order_id, po.purchase_date, po.total_amount,
                       po.status, po.payment_method, s.supplier_name
                FROM purchase_order po
                INNER JOIN supplier s ON s.supplier_id = po.supplier_id
                WHERE (:supplier_id IS NULL OR po.supplier_id = :supplier_id)
                  AND (:status_filter IS NULL OR po.status = :status_filter)
                  AND (:start_date IS NULL OR po.purchase_date >= :start_date)
                  AND (:end_date IS NULL OR po.purchase_date < DATE_ADD(:end_date, INTERVAL 1 DAY))
                ORDER BY po.purchase_order_id DESC
                """
            ),
            {
                "supplier_id": supplier_id,
                "status_filter": status_filter,
                "start_date": start_date,
                "end_date": end_date,
            },
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢採購單清單失敗，請稍後再試") from exc
    return success_response("查詢採購單清單成功", [dict(row) for row in rows])


@router.get("/sales-orders", response_model=ApiResponse[list[SalesOrderListResponse]])
def list_sales_orders(
    customer_id: int | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    start_date: str | None = None,
    end_date: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    try:
        rows = db.execute(
            text(
                """
                SELECT so.sales_order_id, so.sales_date, so.total_amount,
                       so.status, so.payment_method, c.customer_name
                FROM sales_order so
                INNER JOIN customer c ON c.customer_id = so.customer_id
                WHERE (:customer_id IS NULL OR so.customer_id = :customer_id)
                  AND (:status_filter IS NULL OR so.status = :status_filter)
                  AND (:start_date IS NULL OR so.sales_date >= :start_date)
                  AND (:end_date IS NULL OR so.sales_date < DATE_ADD(:end_date, INTERVAL 1 DAY))
                ORDER BY so.sales_order_id DESC
                """
            ),
            {
                "customer_id": customer_id,
                "status_filter": status_filter,
                "start_date": start_date,
                "end_date": end_date,
            },
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢銷售單清單失敗，請稍後再試") from exc
    return success_response("查詢銷售單清單成功", [dict(row) for row in rows])


def _get_purchase_order(purchase_order_id: int, db: Session) -> dict:
    try:
        order = db.execute(
            text(
                """
                SELECT po.purchase_order_id, po.supplier_id, s.supplier_name,
                       po.purchase_date, po.total_amount, po.status, po.payment_method
                FROM purchase_order po
                INNER JOIN supplier s ON s.supplier_id = po.supplier_id
                WHERE po.purchase_order_id = :purchase_order_id
                """
            ),
            {"purchase_order_id": purchase_order_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢採購單資料失敗，請稍後再試") from exc
    if order is None:
        raise HTTPException(status_code=404, detail="找不到指定採購單")

    try:
        items = db.execute(
            text(
                """
                SELECT poi.purchase_order_item_id, poi.product_id, p.product_code,
                       p.product_name, poi.quantity, poi.purchase_price, poi.subtotal
                FROM purchase_order_item poi
                INNER JOIN product p ON p.product_id = poi.product_id
                WHERE poi.purchase_order_id = :purchase_order_id
                ORDER BY poi.purchase_order_item_id
                """
            ),
            {"purchase_order_id": purchase_order_id},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢採購單明細失敗，請稍後再試") from exc
    data = dict(order)
    data["items"] = [dict(row) for row in items]
    return data


@router.get("/purchase-orders/{purchase_order_id}", response_model=ApiResponse[PurchaseOrderResponse])
def get_purchase_order(purchase_order_id: int, db: Session = Depends(get_db)) -> dict:
    return success_response("查詢採購單資料成功", _get_purchase_order(purchase_order_id, db))


def _get_sales_order(sales_order_id: int, db: Session) -> dict:
    try:
        order = db.execute(
            text(
                """
                SELECT so.sales_order_id, so.customer_id, c.customer_name,
                       so.sales_date, so.total_amount, so.status, so.payment_method
                FROM sales_order so
                INNER JOIN customer c ON c.customer_id = so.customer_id
                WHERE so.sales_order_id = :sales_order_id
                """
            ),
            {"sales_order_id": sales_order_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢銷售單資料失敗，請稍後再試") from exc
    if order is None:
        raise HTTPException(status_code=404, detail="找不到指定銷售單")

    try:
        items = db.execute(
            text(
                """
                SELECT soi.sales_order_item_id, soi.product_id, p.product_code,
                       p.product_name, soi.quantity, soi.sales_price, soi.subtotal
                FROM sales_order_item soi
                INNER JOIN product p ON p.product_id = soi.product_id
                WHERE soi.sales_order_id = :sales_order_id
                ORDER BY soi.sales_order_item_id
                """
            ),
            {"sales_order_id": sales_order_id},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢銷售單明細失敗，請稍後再試") from exc
    data = dict(order)
    data["items"] = [dict(row) for row in items]
    return data


@router.get("/sales-orders/{sales_order_id}", response_model=ApiResponse[SalesOrderResponse])
def get_sales_order(sales_order_id: int, db: Session = Depends(get_db)) -> dict:
    return success_response("查詢銷售單資料成功", _get_sales_order(sales_order_id, db))


@router.post(
    "/purchase-orders",
    response_model=ApiResponse[PurchaseOrderResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(
    payload: PurchaseOrderCreate,
    db: Session = Depends(get_db),
) -> dict:
    try:
        order_result = db.execute(
            text(
                """
                INSERT INTO purchase_order
                    (supplier_id, purchase_date, total_amount, status, payment_method)
                VALUES
                    (:supplier_id, NOW(), 0, :status, :payment_method)
                """
            ),
            {
                "supplier_id": payload.supplier_id,
                "status": payload.status,
                "payment_method": payload.payment_method,
            },
        )
        purchase_order_id = order_result.lastrowid

        for item in payload.items:
            price = item.price if item.price is not None else get_product_price(db, item.product_id)
            db.execute(
                text(
                    """
                    INSERT INTO purchase_order_item
                        (purchase_order_id, product_id, quantity, purchase_price)
                    VALUES
                        (:purchase_order_id, :product_id, :quantity, :purchase_price)
                    """
                ),
                {
                    "purchase_order_id": purchase_order_id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "purchase_price": price,
                },
            )
            db.execute(
                text(
                    """
                    INSERT INTO inventory_record
                        (product_id, record_time, change_type, change_quantity)
                    VALUES
                        (:product_id, NOW(), '入庫', :change_quantity)
                    """
                ),
                {"product_id": item.product_id, "change_quantity": item.quantity},
            )

        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "建立採購單失敗，請確認供應商、商品、數量或價格是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，建立採購單失敗，請稍後再試")

    return success_response("建立採購單成功", _get_purchase_order(purchase_order_id, db))


@router.patch(
    "/purchase-orders/{purchase_order_id}/status",
    response_model=ApiResponse[PurchaseOrderResponse],
)
def update_purchase_order_status(
    purchase_order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
) -> dict:
    if payload.status == "已取消":
        return cancel_purchase_order(purchase_order_id, db)

    current = _get_purchase_order(purchase_order_id, db)
    if current["status"] == "已取消":
        raise HTTPException(status_code=400, detail="已取消的採購單不可再變更狀態")
    if current["status"] == "已完成" and payload.status == "待處理":
        raise HTTPException(status_code=400, detail="已完成的採購單不可改回待處理")
    try:
        db.execute(
            text(
                """
                UPDATE purchase_order
                SET status = :status
                WHERE purchase_order_id = :purchase_order_id
                """
            ),
            {"purchase_order_id": purchase_order_id, "status": payload.status},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "更新採購單狀態失敗，請確認狀態是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，更新採購單狀態失敗，請稍後再試")
    return success_response("更新採購單狀態成功", _get_purchase_order(purchase_order_id, db))


@router.patch(
    "/purchase-orders/{purchase_order_id}/cancel",
    response_model=ApiResponse[PurchaseOrderResponse],
)
def cancel_purchase_order(purchase_order_id: int, db: Session = Depends(get_db)) -> dict:
    order = _get_purchase_order(purchase_order_id, db)
    if order["status"] == "已取消":
        raise HTTPException(status_code=400, detail="此採購單已取消")

    try:
        for item in order["items"]:
            db.execute(
                text(
                    """
                    INSERT INTO inventory_record
                        (product_id, record_time, change_type, change_quantity)
                    VALUES
                        (:product_id, NOW(), '調整', :change_quantity)
                    """
                ),
                {
                    "product_id": item["product_id"],
                    "change_quantity": -item["quantity"],
                },
            )
        db.execute(
            text(
                """
                UPDATE purchase_order
                SET status = '已取消'
                WHERE purchase_order_id = :purchase_order_id
                """
            ),
            {"purchase_order_id": purchase_order_id},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "取消採購單失敗，請確認庫存是否足夠回沖"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，取消採購單失敗，請稍後再試")

    return success_response("取消採購單成功", _get_purchase_order(purchase_order_id, db))


@router.post(
    "/sales-orders",
    response_model=ApiResponse[SalesOrderResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_sales_order(
    payload: SalesOrderCreate,
    db: Session = Depends(get_db),
) -> dict:
    try:
        order_result = db.execute(
            text(
                """
                INSERT INTO sales_order
                    (customer_id, sales_date, total_amount, status, payment_method)
                VALUES
                    (:customer_id, NOW(), 0, :status, :payment_method)
                """
            ),
            {
                "customer_id": payload.customer_id,
                "status": payload.status,
                "payment_method": payload.payment_method,
            },
        )
        sales_order_id = order_result.lastrowid

        for item in payload.items:
            price = item.price if item.price is not None else get_product_price(db, item.product_id)
            db.execute(
                text(
                    """
                    INSERT INTO sales_order_item
                        (sales_order_id, product_id, quantity, sales_price)
                    VALUES
                        (:sales_order_id, :product_id, :quantity, :sales_price)
                    """
                ),
                {
                    "sales_order_id": sales_order_id,
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "sales_price": price,
                },
            )
            db.execute(
                text(
                    """
                    INSERT INTO inventory_record
                        (product_id, record_time, change_type, change_quantity)
                    VALUES
                        (:product_id, NOW(), '出庫', :change_quantity)
                    """
                ),
                {"product_id": item.product_id, "change_quantity": -item.quantity},
            )

        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "建立銷售單失敗，請確認客戶、商品、數量或庫存是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，建立銷售單失敗，請稍後再試")

    return success_response("建立銷售單成功", _get_sales_order(sales_order_id, db))


@router.patch(
    "/sales-orders/{sales_order_id}/status",
    response_model=ApiResponse[SalesOrderResponse],
)
def update_sales_order_status(
    sales_order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
) -> dict:
    if payload.status == "已取消":
        return cancel_sales_order(sales_order_id, db)

    current = _get_sales_order(sales_order_id, db)
    if current["status"] == "已取消":
        raise HTTPException(status_code=400, detail="已取消的銷售單不可再變更狀態")
    if current["status"] == "已完成" and payload.status == "待處理":
        raise HTTPException(status_code=400, detail="已完成的銷售單不可改回待處理")
    try:
        db.execute(
            text(
                """
                UPDATE sales_order
                SET status = :status
                WHERE sales_order_id = :sales_order_id
                """
            ),
            {"sales_order_id": sales_order_id, "status": payload.status},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "更新銷售單狀態失敗，請確認狀態是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，更新銷售單狀態失敗，請稍後再試")
    return success_response("更新銷售單狀態成功", _get_sales_order(sales_order_id, db))


@router.patch(
    "/sales-orders/{sales_order_id}/cancel",
    response_model=ApiResponse[SalesOrderResponse],
)
def cancel_sales_order(sales_order_id: int, db: Session = Depends(get_db)) -> dict:
    order = _get_sales_order(sales_order_id, db)
    if order["status"] == "已取消":
        raise HTTPException(status_code=400, detail="此銷售單已取消")

    try:
        for item in order["items"]:
            db.execute(
                text(
                    """
                    INSERT INTO inventory_record
                        (product_id, record_time, change_type, change_quantity)
                    VALUES
                        (:product_id, NOW(), '調整', :change_quantity)
                    """
                ),
                {
                    "product_id": item["product_id"],
                    "change_quantity": item["quantity"],
                },
            )
        db.execute(
            text(
                """
                UPDATE sales_order
                SET status = '已取消'
                WHERE sales_order_id = :sales_order_id
                """
            ),
            {"sales_order_id": sales_order_id},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "取消銷售單失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise_order_database_error(exc, "系統錯誤，取消銷售單失敗，請稍後再試")

    return success_response("取消銷售單成功", _get_sales_order(sales_order_id, db))
