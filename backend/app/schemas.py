from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class ProductCreate(BaseModel):
    product_code: str = Field(min_length=1, max_length=50)
    product_name: str = Field(min_length=1, max_length=100)
    category: Literal["文具", "收納", "生活用品"]
    price: Decimal = Field(ge=0)


class ProductUpdate(BaseModel):
    product_name: str | None = Field(default=None, min_length=1, max_length=100)
    category: Literal["文具", "收納", "生活用品"] | None = None
    price: Decimal | None = Field(default=None, ge=0)


class PartnerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    contact_person: str = Field(min_length=1, max_length=50)
    phone: str = Field(min_length=1, max_length=30)
    email: EmailStr | None = None
    city: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=100)


class PartnerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    contact_person: str | None = Field(default=None, min_length=1, max_length=50)
    phone: str | None = Field(default=None, min_length=1, max_length=30)
    email: EmailStr | None = None
    city: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=100)


class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    price: Decimal | None = Field(default=None, ge=0)


class PurchaseOrderCreate(BaseModel):
    supplier_id: int = Field(gt=0)
    payment_method: Literal["現金", "信用卡", "轉帳"]
    status: Literal["待處理", "已完成", "已取消"] = "已完成"
    items: list[OrderItemCreate] = Field(min_length=1)


class SalesOrderCreate(BaseModel):
    customer_id: int = Field(gt=0)
    payment_method: Literal["現金", "信用卡", "轉帳"]
    status: Literal["待處理", "已完成", "已取消"] = "已完成"
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: Literal["待處理", "已完成", "已取消"]


class InventoryAdjustmentCreate(BaseModel):
    product_id: int = Field(gt=0)
    change_type: Literal["入庫", "出庫", "調整"]
    change_quantity: int
