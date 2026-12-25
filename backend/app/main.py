from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from backend.app.core.limiter import limiter
from fastapi.middleware.cors import CORSMiddleware

from backend.app.routers.auth import router as auth_router

from backend.app.routers.customers import router as customers_router

from backend.app.routers.products import router as products_router

from backend.app.routers.orders import router as orders_router

from backend.app.routers.payments import router as payments_router

from backend.app.routers.dashboard import router as dashboard_router

from backend.app.routers.reports import router as reports_router

app = FastAPI(
    title="OrderFlow API",
    description="Sistema de gerenciamento de pedidos para pequenos negócios",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "https://gustavodiasperez.github.io"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.include_router(auth_router)
app.include_router(customers_router)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(payments_router)
app.include_router(dashboard_router)
app.include_router(reports_router)


@app.get("/")
def inicio():
    return {
        "mensagem": "OrderFlow API funcionando!",
        "status": "online"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}