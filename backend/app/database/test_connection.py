
from sqlalchemy import text
from connection import engine

try:
    with engine.connect() as connection:
        resultado = connection.execute(text("SELECT version()"))
        print("CONEXÃO REALIZADA COM SUCESSO!")
        print(resultado.fetchone()[0])

except Exception as erro:
    print("ERRO AO CONECTAR:")
    print(erro)
