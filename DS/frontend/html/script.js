
/* =========================================================
   ESSÊNCIA NOVA - TRÂNSITO INTELIGENTE
   Integração Frontend (5500) com Backend (8000)
   ========================================================= */

// ENDEREÇO DO BACKEND
const API_URL = "http://127.0.0.1:8000";


/* =========================================================
   1. FUNÇÃO PRINCIPAL DE COMUNICAÇÃO
   ========================================================= */

async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_URL}${endpoint}`, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers
            }
        });

        // Verifica se a resposta possui conteúdo
        const texto = await response.text();

        const data = texto ? JSON.parse(texto) : null;

        // Verifica erros da API
        if (!response.ok) {
            const mensagem =
                data?.detail ||
                data?.message ||
                "Erro ao realizar requisição.";

            throw new Error(
                typeof mensagem === "string"
                    ? mensagem
                    : JSON.stringify(mensagem)
            );
        }

        return data;

    } catch (error) {
        console.error("Erro na comunicação com o Backend:", error);
        throw error;
    }
}


/* =========================================================
   2. MÉTODOS HTTP
   ========================================================= */

// GET - Buscar informações
async function apiGet(endpoint) {
    return apiRequest(endpoint, {
        method: "GET"
    });
}

// POST - Inserir / cadastrar
async function apiPost(endpoint, dados) {
    return apiRequest(endpoint, {
        method: "POST",
        body: JSON.stringify(dados)
    });
}

// PUT - Atualizar informações
async function apiPut(endpoint, dados) {
    return apiRequest(endpoint, {
        method: "PUT",
        body: JSON.stringify(dados)
    });
}

// DELETE - Excluir informações
async function apiDelete(endpoint) {
    return apiRequest(endpoint, {
        method: "DELETE"
    });
}


/* =========================================================
   3. USUÁRIOS
   ========================================================= */

// Cadastrar usuário
async function cadastrarUsuario(dados) {
    return apiPost("/usuarios", dados);
}

// Listar usuários
async function listarUsuarios() {
    return apiGet("/usuarios");
}


/* =========================================================
   4. VEÍCULOS
   ========================================================= */

// Cadastrar veículo
async function cadastrarVeiculo(dados) {
    return apiPost("/veiculos", dados);
}

// Listar veículos
async function listarVeiculos() {
    return apiGet("/veiculos");
}

// Buscar veículo específico
async function buscarVeiculo(id) {
    return apiGet(`/veiculos/${id}`);
}

// Atualizar veículo
async function atualizarVeiculo(id, dados) {
    return apiPut(`/veiculos/${id}`, dados);
}

// Excluir veículo
async function excluirVeiculo(id) {
    return apiDelete(`/veiculos/${id}`);
}


/* =========================================================
   5. VIAGENS
   ========================================================= */

// Registrar viagem
async function cadastrarViagem(dados) {
    return apiPost("/viagens", dados);
}

// Listar viagens
async function listarViagens() {
    return apiGet("/viagens");
}

// Buscar viagem específica
async function buscarViagem(id) {
    return apiGet(`/viagens/${id}`);
}

// Atualizar viagem
async function atualizarViagem(id, dados) {
    return apiPut(`/viagens/${id}`, dados);
}

// Excluir viagem
async function excluirViagem(id) {
    return apiDelete(`/viagens/${id}`);
}


/* =========================================================
   6. SERVIÇOS DE EMERGÊNCIA
   ========================================================= */

// Cadastrar serviço
async function cadastrarServicoEmergencia(dados) {
    return apiPost("/servicos-emergencia", dados);
}

// Listar serviços
async function listarServicosEmergencia() {
    return apiGet("/servicos-emergencia");
}

// Buscar serviço específico
async function buscarServicoEmergencia(id) {
    return apiGet(`/servicos-emergencia/${id}`);
}


/* =========================================================
   7. CONTATOS DE CONFIANÇA
   ========================================================= */

// Cadastrar contato
async function cadastrarContatoConfianca(dados) {
    return apiPost("/contatos-confianca", dados);
}

// Listar contatos
async function listarContatosConfianca() {
    return apiGet("/contatos-confianca");
}

// Buscar contato
async function buscarContatoConfianca(id) {
    return apiGet(`/contatos-confianca/${id}`);
}

// Atualizar contato
async function atualizarContatoConfianca(id, dados) {
    return apiPut(`/contatos-confianca/${id}`, dados);
}

// Excluir contato
async function excluirContatoConfianca(id) {
    return apiDelete(`/contatos-confianca/${id}`);
}


/* =========================================================
   8. CONTATOS DE ALERTA
   ========================================================= */

// Cadastrar contato de alerta
async function cadastrarContatoAlerta(dados) {
    return apiPost("/contatos-alerta", dados);
}

// Listar contatos de alerta
async function listarContatosAlerta() {
    return apiGet("/contatos-alerta");
}


/* =========================================================
   9. ALERTAS
   ========================================================= */

// Criar ocorrência
async function cadastrarAlerta(dados) {
    return apiPost("/ocorrencias", dados);
}
// Listar alertas
async function listarAlertas() {
    return apiGet("/alertas");
}


/* =========================================================
   10. AGENTES DE TRÂNSITO
   ========================================================= */

// Cadastrar agente
async function cadastrarAgenteTransito(dados) {
    return apiPost("/agentes-transito", dados);
}

// Listar agentes
async function listarAgentesTransito() {
    return apiGet("/agentes-transito");
}


/* =========================================================
   11. PRODUTOS
   ========================================================= */

// Cadastrar produto
async function cadastrarProduto(dados) {
    return apiPost("/produtos", dados);
}

// Listar produtos
async function listarProdutos() {
    return apiGet("/produtos");
}

// Buscar produto
async function buscarProduto(id) {
    return apiGet(`/produtos/${id}`);
}

// Atualizar produto
async function atualizarProduto(id, dados) {
    return apiPut(`/produtos/${id}`, dados);
}

// Excluir produto
async function excluirProduto(id) {
    return apiDelete(`/produtos/${id}`);
}


/* =========================================================
   12. VENDAS
   ========================================================= */

// Registrar venda
async function cadastrarVenda(dados) {
    return apiPost("/vendas", dados);
}

// Listar vendas
async function listarVendas() {
    return apiGet("/vendas");
}

// Buscar venda específica
async function buscarVenda(id) {
    return apiGet(`/vendas/${id}`);
}


/* =========================================================
   13. ITENS DA VENDA
   ========================================================= */

// Adicionar produto à venda
async function adicionarItemVenda(idVenda, dados) {
    return apiPost(`/vendas/${idVenda}/itens`, dados);
}

// Listar itens de uma venda
async function listarItensVenda(idVenda) {
    return apiGet(`/vendas/${idVenda}/itens`);
}


/* =========================================================
   14. TESTE DE CONEXÃO
   ========================================================= */

async function testarConexaoAPI() {
    try {
        const resposta = await apiGet("/");

        console.log("==================================");
        console.log("ESSÊNCIA NOVA");
        console.log("Backend conectado com sucesso!");
        console.log(resposta);
        console.log("==================================");

        return true;

    } catch (error) {
        console.error("Backend indisponível.");
        return false;
    }
}


/* =========================================================
   15. INICIALIZAÇÃO
   ========================================================= */

console.log("Script.js do Essência Nova carregado.");

testarConexaoAPI();

/* =========================================================
   16. DASHBOARD - ATUALIZAÇÃO DOS CARDS
   ========================================================= */

async function carregarDashboard() {

    try {
        const [viagens, alertas, contatos, veiculos] = await Promise.all([
            listarViagens(),
            listarAlertas(),
            listarContatosConfianca(),
            listarVeiculos()
        ]);

        document.getElementById("totalRotas").textContent = veiculos.length;
        document.getElementById("totalAlertas").textContent = alertas.length;
        document.getElementById("totalViagens").textContent = viagens.length;
        document.getElementById("totalContatos").textContent = contatos.length;

        console.log("Dashboard atualizado com dados do Backend.");

    } catch (error) {
        console.error("Erro ao atualizar Dashboard:", error);
    }
}


/* =========================================================
   17. INICIALIZAÇÃO DO DASHBOARD
   ========================================================= */

   async function carregarDashboard() {

    const atualizarCard = async (id, funcao) =>        {
        const elemento = document.getElementById(id);
        elemento.textContent = "Carregando...";

        try {
            const dados = await funcao();
            elemento.textContent = Array.isArray(dados) ? dados.length : 0;

        } catch (error) {
            elemento.textContent = "0";
            console.error(`Erro ao carregar ${id}:`, error);
        }
    };

    atualizarCard("totalRotas", listarVeiculos);
    atualizarCard("totalAlertas", listarAlertas);
    atualizarCard("totalViagens", listarViagens);
    atualizarCard("totalContatos", listarContatosConfianca);
}


/* =========================================================
   18. EXECUÇÃO AUTOMÁTICA
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {
    carregarDashboard();
});

/* =========================================================
   19. PESQUISA INTELIGENTE DO SISTEMA
   ========================================================= */

   const campoPesquisa = document.getElementById("pesquisaSistema");

   if (campoPesquisa) {
   
       campoPesquisa.addEventListener("keydown", (event) => {
   
           if (event.key !== "Enter") return;
   
           const pesquisa = campoPesquisa.value
               .trim()
               .toLowerCase()
               .normalize("NFD")
               .replace(/[\u0300-\u036f]/g, "");
   
           const paginas = [
               {
                   palavras: ["alerta", "alertas"],
                   pagina: "alertas.html"
               },
               {
                   palavras: ["viagem", "viagens"],
                   pagina: "viagens.html"
               },
               {
                   palavras: ["usuario", "usuarios", "cadastro"],
                   pagina: "usuarios.html"
               },
               {
                   palavras: ["emergencia", "socorro"],
                   pagina: "emergencia.html"
               },
               {
                   palavras: ["mapa", "rota", "rotas", "veiculo", "veiculos"],
                   pagina: "mapa.html"
               }
           ];
   
           const resultado = paginas.find(item =>
               item.palavras.some(palavra => pesquisa.includes(palavra))
           );
   
           if (resultado) {
               window.location.href = resultado.pagina;
           } 
           else if (pesquisa !== "") {
               alert("Não encontramos essa página. Tente pesquisar por Alertas, Viagens, Usuários, Emergência ou Mapa.");
           }
   
       });
   
   }

   /* =========================================================
   20. CARDS CLICÁVEIS DO DASHBOARD
   ========================================================= */

const atalhosDashboard = {
    totalRotas: "mapa.html",
    totalAlertas: "alertas.html",
    totalViagens: "viagens.html",
    totalContatos: "contatos.html"
};

Object.entries(atalhosDashboard).forEach(([id, pagina]) => {

    const elemento = document.getElementById(id);

    if (!elemento) return;

    const card = elemento.closest(".card");

    if (!card) return;

    card.style.cursor = "pointer";

    card.addEventListener("click", () => {
        window.location.href = pagina;
    });

});