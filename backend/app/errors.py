from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def database_business_error_message(exc: Exception) -> str | None:
    original = str(getattr(exc, "orig", exc))
    lower_original = original.lower()

    if "庫存不足" in original or "庫存不可為負" in original or "不可為負數" in original:
        return "庫存不足，無法完成這次操作"
    if "duplicate entry" in lower_original:
        return "資料已存在，請確認編號或唯一欄位是否重複"
    if "foreign key constraint fails" in lower_original:
        return fallback
    if "check constraint" in lower_original:
        return "資料不符合限制條件，請確認數量、價格或金額是否正確"
    if "data truncated" in lower_original:
        return "資料格式不正確，請確認狀態、付款方式或類別是否在允許範圍內"

    return None


def database_error_message(exc: Exception, fallback: str) -> str:
    return database_business_error_message(exc) or fallback


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "輸入資料格式不正確，請確認必填欄位、數量、金額與 Email 格式是否正確",
            "data": None,
        },
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": str(exc.detail),
            "data": None,
        },
    )
