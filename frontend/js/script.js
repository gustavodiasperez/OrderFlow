const API_URL = "https://orderflow-5p64.onrender.com/";

document.getElementById("loginForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const errorElement = document.getElementById("loginError");

    errorElement.textContent = "";

    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Não foi possível entrar.");
        }

        localStorage.setItem("orderflow_token", data.access_token);

        document.getElementById("loginScreen").style.display = "none";

        await carregarDashboard();

    } catch (error) {
        errorElement.textContent = error.message;
    }
});

async function carregarDashboard() {
    const token = localStorage.getItem("orderflow_token");

    if (!token) {
        return;
    }

    try {
        const respostaPedidos = await fetch(`${API_URL}/dashboard/orders`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (respostaPedidos.status === 401) {
            localStorage.removeItem("orderflow_token");
            document.getElementById("loginScreen").style.display = "flex";
            throw new Error("Sessão expirada. Faça login novamente.");
        }

        if (!respostaPedidos.ok) {
            throw new Error("Erro ao carregar os pedidos.");
        }

        const pedidos = await respostaPedidos.json();

        const respostaFinanceiro = await fetch(`${API_URL}/dashboard/finance`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!respostaFinanceiro.ok) {
            throw new Error("Erro ao carregar o financeiro.");
        }

        const financeiro = await respostaFinanceiro.json();

        document.getElementById("faturamento").textContent =
            Number(financeiro.faturamento_total).toLocaleString("pt-BR", {
                style: "currency",
                currency: "BRL"
            });

        const respostaLista = await fetch(`${API_URL}/orders/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!respostaLista.ok) {
            throw new Error("Erro ao carregar a lista de pedidos.");
        }

        const listaPedidos = await respostaLista.json();

        const tabela = document.getElementById("recentOrdersBody");

        if (listaPedidos.length === 0) {
            tabela.innerHTML = `
                <tr>
                    <td colspan="4">Nenhum pedido cadastrado.</td>
                </tr>
            `;
        } else {
            tabela.innerHTML = listaPedidos.slice(0, 5).map(pedido => `
                <tr>
                    <td>#${pedido.id}</td>
                    <td>${pedido.customer_id}</td>
                    <td>
                        <span class="status-badge status-${pedido.status}">
                            ${pedido.status.replace("_", " ")}</td>
                        </span>
                    </td>
                    <td>${Number(pedido.total).toLocaleString("pt-BR", {
                        style: "currency",
                        currency: "BRL"
                    })}</td>
                </tr>
            `).join("");
        }

        document.getElementById("totalRecebido").textContent =
            Number(financeiro.total_recebido).toLocaleString("pt-BR", {
                style: "currency",
                currency: "BRL"
            });

        document.getElementById("totalPedidos").textContent = pedidos.total_pedidos;
        document.getElementById("pedidosPendentes").textContent = pedidos.pendentes;

    } catch (error) {
        console.error("Erro no Dashboard:", error);
    }
}

let clienteEditandoId = null;
let produtoEditandoId = null;

async function carregarProdutos() {
    const token = localStorage.getItem("orderflow_token");
    const tabela = document.getElementById("produtosTableBody");

    try {
        const resposta = await fetch(`${API_URL}/products/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Erro ao carregar os produtos.");
        }

        const produtos = await resposta.json();

        if (produtos.length === 0) {
            tabela.innerHTML = `
                <tr>
                    <td colspan="4">Nenhum produto cadastrado.</td>
                </tr>
            `;
            return;
        }

        tabela.innerHTML = produtos.map(produto => `
            <tr>
                <td>${produto.name}</td>
                <td>${Number(produto.price).toLocaleString("pt-BR", {
                    style: "currency",
                    currency: "BRL"
                })}</td>
                <td>${produto.stock}</td>
                <td>
                    <button class="edit-button" onclick="editarProduto(${produto.id})">
                        Editar
                    </button>
                    <button class="delete-button" onclick="excluirProduto(${produto.id})">
                        Excluir
                    </button>
                </td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Erro ao carregar produtos:", error);
        tabela.innerHTML = `
            <tr>
                <td colspan="4">Erro ao carregar produtos.</td>
            </tr>
        `;
    }
}

async function carregarClientes() {
    const token = localStorage.getItem("orderflow_token");
    const tabela = document.getElementById("clientesTableBody");

    try {
        const resposta = await fetch(`${API_URL}/customers/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Erro ao carregar os clientes.");
        }

        const clientes = await resposta.json();

        if (clientes.length === 0) {
            tabela.innerHTML = `
                <tr>
                    <td colspan="3">Nenhum cliente cadastrado.</td>
                </tr>
            `;
            return;
        }

        tabela.innerHTML = clientes.map(cliente => `
            <tr>
                <td>${cliente.name}</td>
                <td>${cliente.email || "-"}</td>
                <td>${cliente.phone || "-"}</td>
                <td>
                    <button class="edit-button" onclick="editarCliente(${cliente.id})">
                        Editar
                    </button>
                    <button class="delete-button" onclick="excluirCliente(${cliente.id})">
                        Excluir
                    </button>
                </td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Erro ao carregar clientes:", error);
        tabela.innerHTML = `
            <tr>
                <td colspan="3">Erro ao carregar clientes.</td>
            </tr>
        `;
    }
}


document.getElementById("logoutButton").addEventListener("click", () => {
    localStorage.removeItem("orderflow_token");

    document.getElementById("loginScreen").style.display = "flex";
});

document.querySelectorAll("nav a[data-page]").forEach(link => {
    link.addEventListener("click", (event) => {
        event.preventDefault();

        const page = link.dataset.page;
        const pageElement = document.getElementById(`${page}Page`);
        console.log("Página clicada:", page);
        console.log("Elemento encontrado:", pageElement);

        if (!pageElement) {
            alert("Essa página ainda está em desenvolvimento.");
            return;
        }

        document.querySelectorAll(".page-section").forEach(section => {
            section.style.display = "none";
        });

        pageElement.style.display = "block";

        if (page === "clientes") {
            carregarClientes();
        }

        if (page === "produtos") {
            carregarProdutos();
        }

        if (page === "pedidos") {
            carregarPedidos();
        }   

        document.querySelectorAll("nav a").forEach(item => {
            item.classList.remove("active");
        });

        link.classList.add("active");
    });
});

document.getElementById("novoClienteButton").addEventListener("click", () => {
    document.getElementById("clienteFormContainer").style.display = "block";
});

document.getElementById("cancelarClienteButton").addEventListener("click", () => {
    document.getElementById("clienteForm").reset();

    clienteEditandoId = null;

    document.getElementById("clienteFormTitulo").textContent = "Novo cliente";
    document.getElementById("salvarClienteButton").textContent = "Salvar cliente";

    document.getElementById("clienteFormError").textContent = "";
    document.getElementById("clienteFormContainer").style.display = "none";
});

document.getElementById("clienteForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const token = localStorage.getItem("orderflow_token");
    const errorElement = document.getElementById("clienteFormError");

    const cliente = {
        name: document.getElementById("clienteNome").value.trim(),
        email: document.getElementById("clienteEmail").value.trim() || null,
        phone: document.getElementById("clienteTelefone").value.trim() || null,
        address: document.getElementById("clienteEndereco").value.trim() || null
    };

    errorElement.textContent = "";

    try {
        const resposta = await fetch(
            clienteEditandoId
                ? `${API_URL}/customers/${clienteEditandoId}`
                : `${API_URL}/customers/`,
            {
                method: clienteEditandoId ? "PUT" : "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify(cliente)
            }
        );

        const data = await resposta.json();

        if (!resposta.ok) {
            throw new Error(data.detail || "Erro ao cadastrar cliente.");
        }

        document.getElementById("clienteForm").reset();

        clienteEditandoId = null;

        document.getElementById("clienteFormTitulo").textContent = "Novo cliente";
        document.getElementById("salvarClienteButton").textContent = "Salvar cliente";

        document.getElementById("clienteFormContainer").style.display = "none";

        await carregarClientes();

    } catch (error) {
        errorElement.textContent = error.message;
    }
});

async function excluirCliente(clienteId) {
    const confirmar = confirm("Tem certeza que deseja excluir este cliente?");

    if (!confirmar) {
        return;
    }

    const token = localStorage.getItem("orderflow_token");

    try {
        const resposta = await fetch(`${API_URL}/customers/${clienteId}`, {
            method: "DELETE",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Não foi possível excluir o cliente.");
        }

        await carregarClientes();

    } catch (error) {
        alert(error.message);
    }
}

async function editarCliente(clienteId) {
    const token = localStorage.getItem("orderflow_token");

    try {
        const resposta = await fetch(`${API_URL}/customers/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Erro ao buscar clientes.");
        }

        const clientes = await resposta.json();
        const cliente = clientes.find(c => c.id === clienteId);

        if (!cliente) {
            throw new Error("Cliente não encontrado.");
        }

        clienteEditandoId = clienteId;

        document.getElementById("clienteFormTitulo").textContent = "Editar cliente";
        document.getElementById("salvarClienteButton").textContent = "Salvar alterações";

        document.getElementById("clienteNome").value = cliente.name;
        document.getElementById("clienteEmail").value = cliente.email || "";
        document.getElementById("clienteTelefone").value = cliente.phone || "";
        document.getElementById("clienteEndereco").value = cliente.address || "";

        document.getElementById("clienteFormContainer").style.display = "block";

    } catch (error) {
        alert(error.message);
    }
}

document.getElementById("novoProdutoButton").addEventListener("click", () => {
    document.getElementById("produtoFormContainer").style.display = "block";
});

document.getElementById("cancelarProdutoButton").addEventListener("click", () => {
    document.getElementById("produtoForm").reset();

    produtoEditandoId = null;

    document.getElementById("produtoFormTitulo").textContent = "Novo produto";
    document.getElementById("salvarProdutoButton").textContent = "Salvar produto";

    document.getElementById("produtoFormError").textContent = "";
    document.getElementById("produtoFormContainer").style.display = "none";
});

document.getElementById("produtoForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const token = localStorage.getItem("orderflow_token");
    const errorElement = document.getElementById("produtoFormError");

    const produto = {
        name: document.getElementById("produtoNome").value.trim(),
        description: document.getElementById("produtoDescricao").value.trim() || null,
        price: Number(document.getElementById("produtoPreco").value),
        stock: Number(document.getElementById("produtoEstoque").value)
    };

    errorElement.textContent = "";

    try {
        const resposta = await fetch(
            produtoEditandoId
                ? `${API_URL}/products/${produtoEditandoId}`
                : `${API_URL}/products/`,
            {
                method: produtoEditandoId ? "PUT" : "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify(produto)
            }
        );

        const data = await resposta.json();

        if (!resposta.ok) {
            throw new Error(data.detail || "Erro ao cadastrar produto.");
        }

        document.getElementById("produtoForm").reset();

        produtoEditandoId = null;

        document.getElementById("produtoFormTitulo").textContent = "Novo produto";
        document.getElementById("salvarProdutoButton").textContent = "Salvar produto";

        document.getElementById("produtoFormContainer").style.display = "none";

        await carregarProdutos();

    } catch (error) {
        errorElement.textContent = error.message;
    }
});

async function editarProduto(produtoId) {
    const token = localStorage.getItem("orderflow_token");

    try {
        const resposta = await fetch(`${API_URL}/products/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Erro ao buscar produtos.");
        }

        const produtos = await resposta.json();
        const produto = produtos.find(p => p.id === produtoId);

        if (!produto) {
            throw new Error("Produto não encontrado.");
        }

        produtoEditandoId = produtoId;

        document.getElementById("produtoFormTitulo").textContent = "Editar produto";
        document.getElementById("salvarProdutoButton").textContent = "Salvar alterações";

        document.getElementById("produtoNome").value = produto.name;
        document.getElementById("produtoDescricao").value = produto.description || "";
        document.getElementById("produtoPreco").value = produto.price;
        document.getElementById("produtoEstoque").value = produto.stock;

        document.getElementById("produtoFormContainer").style.display = "block";

    } catch (error) {
        alert(error.message);
    }
}

async function excluirProduto(produtoId) {
    const confirmar = confirm("Tem certeza que deseja excluir este produto?");

    if (!confirmar) {
        return;
    }

    const token = localStorage.getItem("orderflow_token");

    try {
        const resposta = await fetch(`${API_URL}/products/${produtoId}`, {
            method: "DELETE",
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            const data = await resposta.json();
            throw new Error(data.detail || "Erro ao excluir produto.");
        }

        await carregarProdutos();

    } catch (error) {
        alert(error.message);
    }
}

async function carregarPedidos() {
    const token = localStorage.getItem("orderflow_token");
    const tabela = document.getElementById("pedidosTableBody");

    try {
        const resposta = await fetch(`${API_URL}/orders/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!resposta.ok) {
            throw new Error("Erro ao carregar pedidos.");
        }

        const pedidos = await resposta.json();

        const respostaClientes = await fetch(`${API_URL}/customers/`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const clientes = await respostaClientes.json();

        if (pedidos.length === 0) {
            tabela.innerHTML = `
                <tr>
                    <td colspan="5">Nenhum pedido cadastrado.</td>
                </tr>
            `;
            return;
        }

        tabela.innerHTML = pedidos.map(pedido => `
            <tr>
                <td>#${pedido.id}</td>
                <td>${clientes.find(cliente => cliente.id === pedido.customer_id)?.name || "Cliente não encontrado"}</td>
                <td>${pedido.status.replace("_", " ")}</td>
                <td>${Number(pedido.total).toLocaleString("pt-BR", {
                    style: "currency",
                    currency: "BRL"
                })}</td>
                <td>
                    <select onchange="atualizarStatusPedido(${pedido.id}, this.value)">
                        <option value="pendente" ${pedido.status === "pendente" ? "selected" : ""}>Pendente</option>
                        <option value="em_preparo" ${pedido.status === "em_preparo" ? "selected" : ""}>Em preparo</option>
                        <option value="concluido" ${pedido.status === "concluido" ? "selected" : ""}>Concluído</option>
                        <option value="cancelado" ${pedido.status === "cancelado" ? "selected" : ""}>Cancelado</option>
                    </select>
                </td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Erro ao carregar pedidos:", error);
        tabela.innerHTML = `
            <tr>
                <td colspan="5">Erro ao carregar pedidos.</td>
            </tr>
        `;
    }
}

document.getElementById("novoPedidoButton").addEventListener("click", async () => {
    document.getElementById("pedidoFormContainer").style.display = "block";

    await carregarOpcoesPedido();
});

document.getElementById("cancelarPedidoButton").addEventListener("click", () => {
    document.getElementById("pedidoForm").reset();

    document.getElementById("pedidoFormError").textContent = "";
    document.getElementById("pedidoFormContainer").style.display = "none";
});

async function carregarOpcoesPedido() {
    const token = localStorage.getItem("orderflow_token");

    try {
        const [respostaClientes, respostaProdutos] = await Promise.all([
            fetch(`${API_URL}/customers/`, {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }),
            fetch(`${API_URL}/products/`, {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            })
        ]);

        if (!respostaClientes.ok || !respostaProdutos.ok) {
            throw new Error("Erro ao carregar clientes ou produtos.");
        }

        const clientes = await respostaClientes.json();
        const produtos = await respostaProdutos.json();

        document.getElementById("pedidoCliente").innerHTML =
            '<option value="">Selecione um cliente</option>' +
            clientes.map(cliente =>
                `<option value="${cliente.id}">${cliente.name}</option>`
            ).join("");

        document.getElementById("pedidoProduto").innerHTML =
            '<option value="">Selecione um produto</option>' +
            produtos.map(produto =>
                `<option value="${produto.id}">${produto.name} (Estoque: ${produto.stock})</option>`
            ).join("");

    } catch (error) {
        document.getElementById("pedidoFormError").textContent = error.message;
    }
}

document.getElementById("pedidoForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const token = localStorage.getItem("orderflow_token");
    const errorElement = document.getElementById("pedidoFormError");

    const pedido = {
        customer_id: Number(document.getElementById("pedidoCliente").value),
        notes: document.getElementById("pedidoObservacoes").value.trim() || null,
        items: [
            {
                product_id: Number(document.getElementById("pedidoProduto").value),
                quantity: Number(document.getElementById("pedidoQuantidade").value)
            }
        ]
    };

    errorElement.textContent = "";

    try {
        const resposta = await fetch(`${API_URL}/orders/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify(pedido)
        });

        const data = await resposta.json();

        if (!resposta.ok) {
            throw new Error(data.detail || "Erro ao criar pedido.");
        }

        document.getElementById("pedidoForm").reset();
        document.getElementById("pedidoFormContainer").style.display = "none";

        await carregarPedidos();
        await carregarDashboard();

    } catch (error) {
        errorElement.textContent = error.message;
    }
});

async function atualizarStatusPedido(pedidoId, novoStatus) {
    const token = localStorage.getItem("orderflow_token");

    try {
        const resposta = await fetch(`${API_URL}/orders/${pedidoId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({
                status: novoStatus
            })
        });

        const data = await resposta.json();

        if (!resposta.ok) {
            throw new Error(data.detail || "Erro ao atualizar status.");
        }

        await carregarPedidos();
        await carregarDashboard();

        alert("Status do pedido atualizado!");

    } catch (error) {
        alert(error.message);
        await carregarPedidos();
    }
}