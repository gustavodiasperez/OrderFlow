from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.database.connection import get_db
from backend.app.dependencies.auth import get_current_user

from backend.app.models.user import User
from backend.app.models.order import Order
from backend.app.models.payment import Payment


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/orders")
def dashboard_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_pedidos = db.query(func.count(Order.id)).filter(
        Order.user_id == current_user.id
    ).scalar()

    pedidos_pendentes = db.query(func.count(Order.id)).filter(
        Order.user_id == current_user.id,
        Order.status == "pendente"
    ).scalar()

    pedidos_em_preparo = db.query(func.count(Order.id)).filter(
        Order.user_id == current_user.id,
        Order.status == "em_preparo"
    ).scalar()

    pedidos_concluidos = db.query(func.count(Order.id)).filter(
        Order.user_id == current_user.id,
        Order.status == "concluido"
    ).scalar()

    pedidos_cancelados = db.query(func.count(Order.id)).filter(
        Order.user_id == current_user.id,
        Order.status == "cancelado"
    ).scalar()

    return {
        "total_pedidos": total_pedidos,
        "pendentes": pedidos_pendentes,
        "em_preparo": pedidos_em_preparo,
        "concluidos": pedidos_concluidos,
        "cancelados": pedidos_cancelados
    }

@router.get("/finance")
def dashboard_finance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    faturamento_total = db.query(
        func.coalesce(func.sum(Order.total), 0)
    ).filter(
        Order.user_id == current_user.id,
        Order.status != "cancelado"
    ).scalar()

    total_recebido = db.query(
        func.coalesce(func.sum(Payment.amount), 0)
    ).join(
        Order,
        Payment.order_id == Order.id
    ).filter(
        Order.user_id == current_user.id,
        Order.status != "cancelado",
        Payment.status == "pago"
    ).scalar()

    return {
        "faturamento_total": faturamento_total,
        "total_recebido": total_recebido,
        "total_a_receber": faturamento_total - total_recebido
    }