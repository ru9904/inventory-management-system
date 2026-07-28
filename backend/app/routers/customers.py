from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db
from app.errors import database_error_message
from app.responses import success_response
from app.schemas import ApiResponse, CustomerResponse, PartnerCreate, PartnerUpdate

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=ApiResponse[list[CustomerResponse]])
def list_customers(keyword: str | None = None, db: Session = Depends(get_db)) -> dict:
    keyword_filter = f"%{keyword}%" if keyword else None
    try:
        rows = db.execute(
            text(
                """
                SELECT customer_id, customer_name, contact_person, phone, email,
                       city, address, created_at, updated_at
                FROM customer
                WHERE (:keyword IS NULL
                       OR customer_name LIKE :keyword
                       OR contact_person LIKE :keyword
                       OR phone LIKE :keyword
                       OR email LIKE :keyword
                       OR city LIKE :keyword)
                ORDER BY customer_id
                """
            ),
            {"keyword": keyword_filter},
        ).mappings()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢客戶清單失敗，請稍後再試") from exc
    return success_response("查詢客戶清單成功", [dict(row) for row in rows])


def _get_customer(customer_id: int, db: Session) -> dict:
    try:
        row = db.execute(
            text(
                """
                SELECT customer_id, customer_name, contact_person, phone, email,
                       city, address, created_at, updated_at
                FROM customer
                WHERE customer_id = :customer_id
                """
            ),
            {"customer_id": customer_id},
        ).mappings().first()
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="系統錯誤，查詢客戶資料失敗，請稍後再試") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="找不到指定客戶")
    return dict(row)


@router.get("/{customer_id}", response_model=ApiResponse[CustomerResponse])
def get_customer(customer_id: int, db: Session = Depends(get_db)) -> dict:
    return success_response("查詢客戶資料成功", _get_customer(customer_id, db))


@router.post(
    "",
    response_model=ApiResponse[CustomerResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_customer(payload: PartnerCreate, db: Session = Depends(get_db)) -> dict:
    try:
        result = db.execute(
            text(
                """
                INSERT INTO customer
                    (customer_name, contact_person, phone, email, city, address)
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
            detail=database_error_message(exc, "新增客戶失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，新增客戶失敗，請稍後再試") from exc

    return success_response("新增客戶成功", _get_customer(result.lastrowid, db))


@router.put("/{customer_id}", response_model=ApiResponse[CustomerResponse])
def update_customer(
    customer_id: int,
    payload: PartnerUpdate,
    db: Session = Depends(get_db),
) -> dict:
    current = _get_customer(customer_id, db)
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return success_response("客戶資料未變更", current)

    next_values = {
        "customer_id": customer_id,
        "customer_name": data.get("name", current["customer_name"]),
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
                UPDATE customer
                SET customer_name = :customer_name,
                    contact_person = :contact_person,
                    phone = :phone,
                    email = :email,
                    city = :city,
                    address = :address
                WHERE customer_id = :customer_id
                """
            ),
            next_values,
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "修改客戶失敗，請確認資料是否正確"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，修改客戶失敗，請稍後再試") from exc

    return success_response("修改客戶成功", _get_customer(customer_id, db))


@router.delete("/{customer_id}", response_model=ApiResponse[None])
def delete_customer(customer_id: int, db: Session = Depends(get_db)) -> dict:
    _get_customer(customer_id, db)
    try:
        db.execute(
            text("DELETE FROM customer WHERE customer_id = :customer_id"),
            {"customer_id": customer_id},
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=database_error_message(exc, "此客戶已有銷售單紀錄，無法刪除"),
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="系統錯誤，刪除客戶失敗，請稍後再試") from exc
    return success_response("刪除客戶成功")
