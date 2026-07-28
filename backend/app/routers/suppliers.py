from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import database_error_message
from app.responses import success_response
from app.schemas import ApiResponse, PartnerCreate, PartnerUpdate, SupplierResponse

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.get("", response_model=ApiResponse[list[SupplierResponse]])
def list_suppliers(keyword: str | None = None, db: Session = Depends(get_db)) -> dict:
    keyword_filter = f"%{keyword}%" if keyword else None
    try:
        rows = db.execute(
            text(
                """
                SELECT supplier_id, supplier_name, contact_person, phone, email,
                       city, address, created_at, updated_at
                FROM supplier
                WHERE (:keyword IS NULL
                       OR supplier_name LIKE :keyword
                       OR contact_person LIKE :keyword
                       OR phone LIKE :keyword
                       OR email LIKE :keyword
                       OR city LIKE :keyword)
                ORDER BY supplier_id
                """
            ),
            {"keyword": keyword_filter},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢供應商清單失敗，請稍後再試") from exc
    return success_response("查詢供應商清單成功", [dict(row) for row in rows])


def _get_supplier(supplier_id: int, db: Session) -> dict:
    try:
        row = db.execute(
            text(
                """
                SELECT supplier_id, supplier_name, contact_person, phone, email,
                       city, address, created_at, updated_at
                FROM supplier
                WHERE supplier_id = :supplier_id
                """
            ),
            {"supplier_id": supplier_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢供應商資料失敗，請稍後再試") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="找不到指定供應商")
    return dict(row)


@router.get("/{supplier_id}", response_model=ApiResponse[SupplierResponse])
def get_supplier(supplier_id: int, db: Session = Depends(get_db)) -> dict:
    return success_response("查詢供應商資料成功", _get_supplier(supplier_id, db))


@router.post(
    "",
    response_model=ApiResponse[SupplierResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_supplier(payload: PartnerCreate, db: Session = Depends(get_db)) -> dict:
    try:
        result = db.execute(
            text(
                """
                INSERT INTO supplier
                    (supplier_name, contact_person, phone, email, city, address)
                VALUES
                    (:name, :contact_person, :phone, :email, :city, :address)
                """
            ),
            payload.model_dump(),
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "新增供應商失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，新增供應商失敗，請稍後再試") from exc

    return success_response("新增供應商成功", _get_supplier(result.lastrowid, db))


@router.put("/{supplier_id}", response_model=ApiResponse[SupplierResponse])
def update_supplier(
    supplier_id: int,
    payload: PartnerUpdate,
    db: Session = Depends(get_db),
) -> dict:
    current = _get_supplier(supplier_id, db)
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return success_response("供應商資料未變更", current)

    next_values = {
        "supplier_id": supplier_id,
        "supplier_name": data.get("name", current["supplier_name"]),
        "contact_person": data.get("contact_person", current["contact_person"]),
        "phone": data.get("phone", current["phone"]),
        "email": data.get("email", current["email"]),
        "city": data.get("city", current["city"]),
        "address": data.get("address", current["address"]),
    }
    try:
        db.execute(
            text(
                """
                UPDATE supplier
                SET supplier_name = :supplier_name,
                    contact_person = :contact_person,
                    phone = :phone,
                    email = :email,
                    city = :city,
                    address = :address
                WHERE supplier_id = :supplier_id
                """
            ),
            next_values,
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "修改供應商失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，修改供應商失敗，請稍後再試") from exc

    return success_response("修改供應商成功", _get_supplier(supplier_id, db))


@router.delete("/{supplier_id}", response_model=ApiResponse[None])
def delete_supplier(supplier_id: int, db: Session = Depends(get_db)) -> dict:
    _get_supplier(supplier_id, db)
    try:
        db.execute(
            text("DELETE FROM supplier WHERE supplier_id = :supplier_id"),
            {"supplier_id": supplier_id},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "此供應商已有採購單紀錄，無法刪除"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，刪除供應商失敗，請稍後再試") from exc
    return success_response("刪除供應商成功")
