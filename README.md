
# OrderFlow

API REST para gerenciamento de pedidos, desenvolvida com **Python** e **FastAPI**. O projeto foi pensado para pequenos negócios que precisam organizar clientes, produtos, estoque, pedidos e informações de pagamentos em um só lugar.

> **Status:** Backend em desenvolvimento. O frontend está planejado para uma próxima etapa.

## Sobre o projeto

O OrderFlow reúne operações comuns de um fluxo de vendas em uma API: o usuário se autentica, cadastra clientes e produtos, acompanha o estoque, cria pedidos e consulta indicadores e relatórios.

Este projeto também faz parte do meu aprendizado e portfólio na área de desenvolvimento backend.

## Funcionalidades

### Autenticação e usuários
- Cadastro de usuários
- Login com autenticação JWT
- Proteção de rotas

### Clientes
- Cadastro, listagem, atualização e exclusão de clientes

### Produtos e estoque
- Cadastro e atualização de produtos
- Controle de estoque
- Desativação de produtos

### Pedidos
- Criação de pedidos vinculados a clientes e produtos
- Cálculo automático dos valores com base nos produtos cadastrados
- Atualização do status dos pedidos
- Cancelamento de pedidos com restauração do estoque

### Pagamentos
- Registro de pagamentos
- Suporte a pagamentos parciais
- Consulta de pagamentos
- Resumo financeiro por pedido

**Observação:** o registro de pagamentos ainda não está integrado a um gateway. O projeto não processa cobranças reais nem confirma pagamentos automaticamente.

### Dashboard e relatórios
- Resumo de pedidos
- Indicadores financeiros
- Relatório de vendas
- Produtos mais vendidos
- Relatório de pagamentos

## Tecnologias

- **Linguagem:** Python 3.13
- **API:** FastAPI
- **Banco de dados:** PostgreSQL
- **ORM:** SQLAlchemy
- **Validação de dados:** Pydantic
- **Autenticação:** JWT
- **Testes:** Pytest
- **Proteção contra excesso de tentativas:** SlowAPI

## Como executar localmente

### 1. Clone o repositório

```bash
git clone https://github.com/gustavodiasperez/OrderFlow.git
cd OrderFlow
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv
```

No Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Instale as dependências

```bash
pip install -r backend_requirements.txt
```

### 4. Configure as variáveis de ambiente

Crie seu arquivo `.env` a partir do exemplo:

```powershell
Copy-Item .env.example .env
```

Edite o arquivo `.env` e informe os dados da conexão com seu PostgreSQL e uma chave secreta:

```env
DATABASE_URL=sua_url_de_conexao_postgresql
SECRET_KEY=sua_chave_secreta
```

Não compartilhe seu arquivo `.env` nem envie credenciais ou chaves secretas para o GitHub.

### 5. Inicie a API

```bash
python -m uvicorn backend.app.main:app --reload
```

## Documentação da API

Com o servidor em execução, acesse:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **Health check:** http://127.0.0.1:8000/health

## Demonstrações

### Visão geral da API
![Swagger geral](docs/images/01-swagger-geral.webp)

### Autenticação
![Rotas de autenticação](docs/images/02-auth.webp)

### Cadastro de usuário
![Cadastro](docs/images/03-register.webp)

### Login
![Login](docs/images/04-login.webp)

### Gerenciamento de pedidos
![Pedidos](docs/images/05-orders.webp)

## Testes

Para executar os testes automatizados:

```bash
python -m pytest backend/tests -v
```

## Próximos passos

- Desenvolver o frontend
- Integrar um gateway de pagamento
- Evoluir a cobertura de testes
- Preparar a aplicação para implantação

## Autor

Desenvolvido por **Gustavo Dias Perez** como projeto de aprendizado e portfólio em desenvolvimento backend.

[Repositório no GitHub](https://github.com/gustavodiasperez/OrderFlow)

