from backend.app.database.connection import Base
from backend.app.models import User, Customer, Product, Order, OrderItem, Payment

print("MODELOS CARREGADOS COM SUCESSO!")

print("\nTabelas identificadas:")
for tabela in Base.metadata.tables:
    print("-", tabela)