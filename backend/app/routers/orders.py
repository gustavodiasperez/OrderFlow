from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal

from backend.app.database.connection import SessionLocal
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.customer import Customer
from backend.app.models.product import Product
from backend.app.models.user import User
from backend.app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderUpdate,
    OrderDetailResponse,
    OrderItemResponse
)
from backend.app.dependencies.auth import get_current_user

router = APIRouter(prefix="/orders", tags=["Pedidos"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        Customer.id == order_data.customer_id,
        Customer.user_id == current_user.id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado."
        )

    try:
        total = Decimal("0.00")
        order_items = []
        quantities = {}

        for item in order_data.items:
            quantities[item.product_id] = (
                quantities.get(item.product_id, 0) + item.quantity
            )

        products = {}

        for product_id, quantity in quantities.items():
            product = db.query(Product).filter(
                Product.id == product_id,
                Product.user_id == current_user.id,
                Product.is_active == True
            ).with_for_update().first()

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail=f"Produto {product_id} não encontrado."
                )

            if product.stock < quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Estoque insuficiente para {product.name}. Disponível: {product.stock}."
                )

            products[product_id] = product

        for item in order_data.items:
            product = products[item.product_id]

            subtotal = product.price * item.quantity
            total += subtotal

            order_items.append({
                "product_id": product.id,
                "quantity": item.quantity,
                "unit_price": product.price,
                "subtotal": subtotal
            })

        for product_id, quantity in quantities.items():
            products[product_id].stock -= quantity

        new_order = Order(
            customer_id=customer.id,
            user_id=current_user.id,
            notes=order_data.notes,
            total=total
        )

        db.add(new_order)
        db.flush()

        for item in order_items:
            db.add(OrderItem(
                order_id=new_order.id,
                **item
            ))

        db.commit()
        db.refresh(new_order)

        return new_order

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erro ao criar pedido."
        )

@router.get("/", response_model=list[OrderResponse])
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(Order.created_at.desc()).all()

    return orders

@router.put("/{order_id}", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    order_data: OrderUpdate,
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
            detail="Este pedido já foi cancelado."
        )

    if order_data.status == "cancelado":
        items = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).all()
        for item in items:
            product = db.query(Product).filter(
                Product.id == item.product_id,
                Product.user_id == current_user.id
            ).with_for_update().first()

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail="Produto do pedido não foi encontrado."
                )
            product.stock += item.quantity

    try:
        order.status = order_data.status

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise

@router.get("/{order_id}", response_model=OrderDetailResponse)
def get_order_details(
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

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    return {
        "id": order.id,
        "status": order.status,
        "total": order.total,
        "notes": order.notes,
        "customer_id": order.customer_id,
        "items": items
    }