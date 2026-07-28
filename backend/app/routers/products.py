from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import database_error_message
from app.responses import success_response
from app.schemas import ApiResponse, ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ApiResponse[list[ProductResponse]])
def list_products(
    keyword: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    keyword_filter = f"%{keyword}%" if keyword else None
    try:
        rows = db.execute(
            text(
                """
                SELECT product_id, product_code, product_name, category, price,
                       quantity, created_at, updated_at
                FROM product
                WHERE (:keyword IS NULL
                       OR product_code LIKE :keyword
                       OR product_name LIKE :keyword)
                  AND (:category IS NULL OR category = :category)
                ORDER BY product_id
                """
            ),
            {"keyword": keyword_filter, "category": category},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢商品清單失敗，請稍後再試") from exc
    return success_response("查詢商品清單成功", [dict(row) for row in rows])


def _get_product(product_id: int, db: Session) -> dict:
    try:
        row = db.execute(
            text(
                """
                SELECT product_id, product_code, product_name, category, price,
                       quantity, created_at, updated_at
                FROM product
                WHERE product_id = :product_id
                """
            ),
            {"product_id": product_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢商品資料失敗，請稍後再試") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="找不到指定商品")
    return dict(row)


@router.get("/{product_id}", response_model=ApiResponse[ProductResponse])
def get_product(product_id: int, db: Session = Depends(get_db)) -> dict:
    return success_response("查詢商品資料成功", _get_product(product_id, db))


@router.post(
    "",
    response_model=ApiResponse[ProductResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> dict:
    try:
        result = db.execute(
            text(
                """
                INSERT INTO product (product_code, product_name, category, price)
                VALUES (:product_code, :product_name, :category, :price)
                """
            ),
            payload.model_dump(),
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "新增商品失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，新增商品失敗，請稍後再試") from exc

    return success_response("新增商品成功", _get_product(result.lastrowid, db))


@router.put("/{product_id}", response_model=ApiResponse[ProductResponse])
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
) -> dict:
    current = _get_product(product_id, db)
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return success_response("商品資料未變更", current)

    next_values = {
        "product_id": product_id,
        "product_name": data.get("product_name", current["product_name"]),
        "category": data.get("category", current["category"]),
        "price": data.get("price", current["price"]),
    }
    try:
        db.execute(
            text(
                """
                UPDATE product
                SET product_name = :product_name,
                    category = :category,
                    price = :price
                WHERE product_id = :product_id
                """
            ),
            next_values,
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "修改商品失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，修改商品失敗，請稍後再試") from exc

    return success_response("修改商品成功", _get_product(product_id, db))


@router.delete("/{product_id}", response_model=ApiResponse[None])
def delete_product(product_id: int, db: Session = Depends(get_db)) -> dict:
    _get_product(product_id, db)
    try:
        db.execute(
            text("DELETE FROM product WHERE product_id = :product_id"),
            {"product_id": product_id},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "此商品已有庫存或訂單紀錄，無法刪除"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，刪除商品失敗，請稍後再試") from exc
    return success_response("刪除商品成功")
