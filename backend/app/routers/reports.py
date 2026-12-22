from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from datetime import datetime

from backend.app.database.connection import get_db
from backend.app.dependencies.auth import get_current_user

from backend.app.models.user import User
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.payment import Payment
from backend.app.models.product import Product


router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

@router.get("/sales")
def sales_report(
    start_date: datetime,
    end_date: datetime,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.status != "cancelado",
        Order.created_at >= start_date,
        Order.created_at <= end_date
    ).all()

    total_vendas = sum(order.total for order in orders)

    return {
        "inicio": start_date,
        "fim": end_date,
        "quantidade_pedidos": len(orders),
        "total_vendas": total_vendas
    }

@router.get("/top-products")
def top_products_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    results = db.query(
        Product.name,
        func.sum(OrderItem.quantity).label("total_vendido")
    ).join(
        OrderItem,
        Product.id == OrderItem.product_id
    ).join(
        Order,
        Order.id == OrderItem.order_id
    ).filter(
        Product.user_id == current_user.id,
        Order.user_id == current_user.id,
        Order.status != "cancelado"
    ).group_by(
        Product.name
    ).order_by(
        func.sum(OrderItem.quantity).desc()
    ).all()

    return [
        {
            "produto": result.name,
            "quantidade_vendida": result.total_vendido
        }
        for result in results
    ]

@router.get("/payments")

def payments_report(
    start_date: datetime,
    end_date: datetime,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payments = db.query(
       func.coalesce(func.sum(Payment.amount), 0)
    ).join(
        Order,
        Payment.order_id == Order.id
    ).filter(
        Order.user_id == current_user.id,
        Order.status != "cancelado",
        Payment.status == "pago",
        Payment.paid_at >= start_date,
        Payment.paid_at <= end_date
    ).scalar()

    return {
        "inicio": start_date,
        "fim": end_date,
        "total_recebido": payments
    }