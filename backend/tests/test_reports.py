
import pytest
from datetime import datetime, timezone
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.connection import Base, get_db
from backend.app.dependencies.auth import get_current_user

from backend.app.models.user import User
from backend.app.models.customer import Customer
from backend.app.models.product import Product
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.payment import Payment


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    user = User(
        name="Usuário Teste",
        email="teste@orderflow.com",
        hashed_password="senha_teste"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    customer = Customer(
        name="Cliente Teste",
        user_id=user.id
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    product = Product(
        name="Produto Teste",
        price=Decimal("50.00"),
        stock=10,
        user_id=user.id
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    data = datetime(2026, 12, 15, tzinfo=timezone.utc)

    order_valid = Order(
        status="em_preparo",
        total=Decimal("100.00"),
        customer_id=customer.id,
        user_id=user.id,
        created_at=data
    )

    order_cancelled = Order(
        status="cancelado",
        total=Decimal("50.00"),
        customer_id=customer.id,
        user_id=user.id,
        created_at=data
    )

    db.add_all([order_valid, order_cancelled])
    db.commit()
    db.refresh(order_valid)
    db.refresh(order_cancelled)

    db.add_all([
        OrderItem(
            order_id=order_valid.id,
            product_id=product.id,
            quantity=2,
            unit_price=Decimal("50.00"),
            subtotal=Decimal("100.00")
        ),
        OrderItem(
            order_id=order_cancelled.id,
            product_id=product.id,
            quantity=9,
            unit_price=Decimal("50.00"),
            subtotal=Decimal("450.00")
        ),
        Payment(
            order_id=order_valid.id,
            amount=Decimal("100.00"),
            method="pix",
            status="pago",
            paid_at=data
        ),
        Payment(
            order_id=order_cancelled.id,
            amount=Decimal("50.00"),
            method="pix",
            status="pago",
            paid_at=data
        )
    ])

    db.commit()

    def override_get_db():
        test_db = TestingSessionLocal()
        try:
            yield test_db
        finally:
            test_db.close()

    def override_get_current_user():
        return user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    test_client = TestClient(app)

    yield test_client

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_sales_report(client):
    response = client.get(
        "/reports/sales",
        params={
            "start_date": "2026-12-01T00:00:00+00:00",
            "end_date": "2026-12-31T23:59:59+00:00"
        }
    )

    assert response.status_code == 200
    assert response.json()["quantidade_pedidos"] == 1
    assert float(response.json()["total_vendas"]) == 100.0


def test_top_products_report(client):
    response = client.get("/reports/top-products")

    assert response.status_code == 200
    assert response.json()[0]["produto"] == "Produto Teste"
    assert response.json()[0]["quantidade_vendida"] == 2


def test_payments_report(client):
    response = client.get(
        "/reports/payments",
        params={
            "start_date": "2026-12-01T00:00:00+00:00",
            "end_date": "2026-12-31T23:59:59+00:00"
        }
    )

    assert response.status_code == 200
    assert float(response.json()["total_recebido"]) == 100.0
