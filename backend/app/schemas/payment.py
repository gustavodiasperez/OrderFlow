from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime


class PaymentCreate(BaseModel):
    amount: Decimal = Field(gt=0)
    method: str = Field(min_length=2, max_length=30)


class PaymentResponse(BaseModel):
    id: int
    order_id: int
    amount: Decimal
    method: str
    status: str
    paid_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PaymentSummary(BaseModel):
    order_id: int
    total: Decimal
    total_pago: Decimal
    restante: Decimal
    status_pagamento: str