
# OrderFlow

API de gerenciamento de pedidos desenvolvida com Python e FastAPI, voltada para pequenos negócios que precisam organizar clientes, produtos, estoque, pedidos e pagamentos.

## Tecnologias utilizadas

- Python 3.13
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT Authentication
- Pytest

## Funcionalidades

### Autenticação
- Cadastro de usuários
- Login com autenticação JWT
- Proteção de rotas

### Clientes
- Cadastro de clientes
- Listagem
- Atualização
- Exclusão

### Produtos
- Cadastro de produtos
- Controle de estoque
- Atualização de produtos
- Desativação de produtos

### Pedidos
- Criação de pedidos
- Associação de produtos e clientes
- Cálculo automático de valores
- Atualização de status
- Cancelamento com restauração de estoque

### Pagamentos
- Registro de pagamentos
- Pagamentos parciais
- Consulta de pagamentos
- Resumo financeiro por pedido

### Dashboard e relatórios
- Resumo de pedidos
- Indicadores financeiros
- Relatório de vendas
- Produtos mais vendidos
- Relatório de pagamentos

## Instalação

Clone o repositório:

```bash
git clone URL_DO_REPOSITORIO
cd OrderFlow
```

Crie e ative o ambiente virtual:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install -r backend_requirements.txt
```

Configure o arquivo `.env` com:

```env
DATABASE_URL=
SECRET_KEY=
```

Execute a API:

```bash
python -m uvicorn backend.app.main:app --reload
```

## Documentação

Após iniciar o servidor:

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

## Testes

Execute:

```bash
python -m pytest backend/tests -v
```

## Status do projeto

Backend em desenvolvimento.

Frontend planejado para uma próxima etapa.

---

Desenvolvido como projeto de aprendizado e portfólio em desenvolvimento backend.
