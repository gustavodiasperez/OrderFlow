from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from sqlalchemy import func

from backend.app.database.connection import get_db
from backend.app.dependencies.auth import get_current_user

from backend.app.models.user import User
from backend.app.models.order import Order
from backend.app.models.payment import Payment

from backend.app.schemas.payment import (
    PaymentCreate,
    PaymentResponse,
    PaymentSummary
)


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


@router.post("/{order_id}", response_model=PaymentResponse, status_code=201)
def create_payment(
    order_id: int,
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido não encontrado."
        )

    if order.status == "cancelado":
        raise HTTPException(
            status_code=400,
            detail="Não é possível pagar um pedido cancelado."
        )

    total_pago = db.query(
        func.coalesce(func.sum(Payment.amount), 0)
    ).filter(
        Payment.order_id == order.id,
        Payment.status == "pago"
    ).scalar()

    valor_restante = order.total - total_pago

    if payment_data.amount > valor_restante:
        raise HTTPException(
            status_code=400,
            detail=f"Valor acima do restante do pedido. Restante: R$ {valor_restante}."
        )

    payment = Payment(
        order_id=order.id,
        amount=payment_data.amount,
        method=payment_data.method,
        status="pago",
        paid_at=datetime.now(timezone.utc)
    )

    try:
        db.add(payment)
        db.commit()
        db.refresh(payment)
        return payment

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erro ao registrar pagamento."
        )

@router.get("/{order_id}", response_model=list[PaymentResponse])
def list_order_payments(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido não encontrado."
        )

    payments = db.query(Payment).filter(
        Payment.order_id == order.id
    ).all()

    return payments

@router.get("/{order_id}/summary", response_model=PaymentSummary)
def payment_summary(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Pedido não encontrado."
        )

    total_pago = db.query(
        func.coalesce(func.sum(Payment.amount), 0)
    ).filter(
        Payment.order_id == order.id,
        Payment.status == "pago"
    ).scalar()

    restante = max(order.total - total_pago, 0)

    if total_pago == 0:
        status = "pendente"
    elif total_pago < order.total:
        status = "parcial"
    else:
        status = "pago"

    return {
        "order_id": order.id,
        "total": order.total,
        "total_pago": total_pago,
        "restante": restante,
        "status_pagamento": status
    }