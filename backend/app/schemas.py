from datetime import datetime
from decimal import Decimal
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, EmailStr, Field


T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: T | None = None


class ProductCreate(BaseModel):
    product_code: str = Field(min_length=1, max_length=50)
    product_name: str = Field(min_length=1, max_length=100)
    category: Literal["文具", "收納", "生活用品"]
    price: Decimal = Field(ge=0)


class ProductUpdate(BaseModel):
    product_name: str | None = Field(default=None, min_length=1, max_length=100)
    category: Literal["文具", "收納", "生活用品"] | None = None
    price: Decimal | None = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    price: Decimal
    quantity: int
    created_at: datetime
    updated_at: datetime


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


class CustomerResponse(BaseModel):
    customer_id: int
    customer_name: str
    contact_person: str
    phone: str
    email: str | None
    city: str | None
    address: str | None
    created_at: datetime
    updated_at: datetime


class SupplierResponse(BaseModel):
    supplier_id: int
    supplier_name: str
    contact_person: str
    phone: str
    email: str | None
    city: str | None
    address: str | None
    created_at: datetime
    updated_at: datetime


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


class PurchaseOrderListResponse(BaseModel):
    purchase_order_id: int
    purchase_date: datetime
    total_amount: Decimal
    status: str
    payment_method: str
    supplier_name: str


class SalesOrderListResponse(BaseModel):
    sales_order_id: int
    sales_date: datetime
    total_amount: Decimal
    status: str
    payment_method: str
    customer_name: str


class PurchaseOrderItemResponse(BaseModel):
    purchase_order_item_id: int
    product_id: int
    product_code: str
    product_name: str
    quantity: int
    purchase_price: Decimal
    subtotal: Decimal


class SalesOrderItemResponse(BaseModel):
    sales_order_item_id: int
    product_id: int
    product_code: str
    product_name: str
    quantity: int
    sales_price: Decimal
    subtotal: Decimal


class PurchaseOrderResponse(BaseModel):
    purchase_order_id: int
    supplier_id: int
    supplier_name: str
    purchase_date: datetime
    total_amount: Decimal
    status: str
    payment_method: str
    items: list[PurchaseOrderItemResponse]


class SalesOrderResponse(BaseModel):
    sales_order_id: int
    customer_id: int
    customer_name: str
    sales_date: datetime
    total_amount: Decimal
    status: str
    payment_method: str
    items: list[SalesOrderItemResponse]


class InventoryAdjustmentCreate(BaseModel):
    product_id: int = Field(gt=0)
    change_type: Literal["入庫", "出庫", "調整"]
    change_quantity: int


class InventoryResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    price: Decimal
    quantity: int
    stock_status: str


class InventoryRecordResponse(BaseModel):
    inventory_record_id: int
    product_id: int
    product_code: str
    product_name: str
    record_time: datetime
    change_type: str
    change_quantity: int
    stock_after: int | None = None


class LowStockResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    quantity: int


class InventoryAdjustmentResponse(BaseModel):
    inventory_record_id: int
    product_id: int
    record_time: datetime
    change_type: str
    change_quantity: int


class SalesSummaryReportResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    sales_quantity: int
    sales_amount: Decimal


class MonthlySalesReportResponse(BaseModel):
    sales_month: str
    order_count: int
    total_amount: Decimal


class MonthlyPurchaseReportResponse(BaseModel):
    purchase_month: str
    order_count: int
    total_amount: Decimal


class TopSalesProductReportResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    sales_quantity: int
    sales_amount: Decimal


class InventoryValueReportResponse(BaseModel):
    product_count: int
    total_quantity: int
    total_value: Decimal


class LowStockReportResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category: str
    quantity: int
