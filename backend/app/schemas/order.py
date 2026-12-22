from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer_id: int
    notes: Optional[str] = None
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    total: Decimal
    notes: Optional[str] = None
    customer_id: int

class OrderUpdate(BaseModel):
    status: str = Field(
        pattern="^(pendente|em_preparo|concluido|cancelado)$"
    )

class OrderItemResponse(BaseModel):
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class OrderDetailResponse(OrderResponse):
    items: list[OrderItemResponse]