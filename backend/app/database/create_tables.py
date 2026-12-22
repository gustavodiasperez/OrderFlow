from backend.app.database.connection import Base, engine
from backend.app import models

Base.metadata.create_all(bind=engine)

print("TABELAS CRIADAS COM SUCESSO!")