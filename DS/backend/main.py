from fastapi.middleware.cors import CORSMiddleware # type: ignore
import bcrypt # type: ignore
from fastapi import FastAPI, HTTPException, Request, status # type: ignore
from fastapi.responses import JSONResponse # type: ignore
from postgrest.exceptions import APIError # type: ignore
import regras_viagem

from database import supabase
import schemas
import schemas_gestao


app = FastAPI(
    title="Essência Nova - Trânsito Inteligente",
    version="1.0.0"
)

app = FastAPI(
    title="Essência Nova - Trânsito Inteligente",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5501",
        "http://localhost:5501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# TRATAMENTO GLOBAL DE ERROS DO SUPABASE
# ==========================================

@app.exception_handler(APIError)
async def supabase_api_error_handler(request: Request, exc: APIError):
    mensagem = exc.message or "Erro no banco de dados."

    if exc.details:
        mensagem += f" Detalhes: {exc.details}"

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": mensagem,
            "code": exc.code
        }
    )


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def hash_senha(senha_plana: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(
        senha_plana.encode("utf-8"),
        salt
    ).decode("utf-8")


# ==========================================
# INÍCIO
# ==========================================

@app.get("/")
def inicio():
    return {
        "mensagem": "API Essência Nova funcionando!"
    }


# ==========================================
# USUÁRIOS
# ==========================================

@app.post("/usuarios", status_code=status.HTTP_201_CREATED)
def criar_usuario(usuario: schemas.UsuarioCreate):

    busca = supabase.table("usuario")\
        .select("id_usuario")\
        .eq("email", usuario.email)\
        .execute()

    if busca.data:
        raise HTTPException(
            status_code=400,
            detail="E-mail já cadastrado."
        )

    dados_usuario = usuario.model_dump(mode="json")
    dados_usuario["senha"] = hash_senha(usuario.senha)

    ultimo_registro = supabase.table("usuario")\
        .select("id_usuario")\
        .order("id_usuario", desc=True)\
        .limit(1)\
        .execute()

    if ultimo_registro.data:
        proximo_id = ultimo_registro.data[0]["id_usuario"] + 1
    else:
        proximo_id = 1

    dados_usuario["id_usuario"] = proximo_id

    resposta = supabase.table("usuario")\
        .insert(dados_usuario)\
        .execute()

    return resposta.data[0]


@app.get("/usuarios")
def listar_usuarios():

    resposta = supabase.table("usuario")\
        .select("*")\
        .execute()

    return resposta.data


# ==========================================
# VIAGENS
# ==========================================

@app.post("/viagens", status_code=status.HTTP_201_CREATED)
def criar_viagem(viagem: dict):

    try:
        resposta = supabase.rpc(
            "criar_viagem_atomica",
            {
                "p_id_usuario": viagem.get("id_usuario"),
                "p_id_veiculo": viagem.get("id_veiculo"),
                "p_origem": viagem.get("origem"),
                "p_destino": viagem.get("destino")
            }
        ).execute()

        return resposta.data

    except Exception as erro:
        mensagem = str(erro)

        if "Usuário não encontrado" in mensagem:
            raise HTTPException(status_code=404, detail="Usuário não encontrado.")

        if "Veículo não encontrado" in mensagem:
            raise HTTPException(status_code=404, detail="Veículo não encontrado.")

        if "não pertence ao usuário" in mensagem:
            raise HTTPException(status_code=400, detail="Este veículo não pertence ao usuário informado.")

        if "obrigatória" in mensagem or "não podem ser iguais" in mensagem:
            raise HTTPException(status_code=400, detail=mensagem)

        raise HTTPException(status_code=400, detail=mensagem)

@app.get("/viagens")
def listar_viagens():

    resposta = supabase.table("viagem")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/viagens/{id_viagem}")
def buscar_viagem(id_viagem: int):

    resposta = supabase.table("viagem")\
        .select("*")\
        .eq("id_viagem", id_viagem)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Viagem não encontrada."
        )

    return resposta.data[0]


@app.put("/viagens/{id_viagem}")
def atualizar_viagem(id_viagem: int, viagem: dict):

    existente = supabase.table("viagem")\
        .select("id_viagem")\
        .eq("id_viagem", id_viagem)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Viagem não encontrada."
        )

    resposta = supabase.table("viagem")\
        .update(viagem)\
        .eq("id_viagem", id_viagem)\
        .execute()

    return resposta.data[0]


@app.delete("/viagens/{id_viagem}")
def excluir_viagem(id_viagem: int):

    existente = supabase.table("viagem")\
        .select("id_viagem")\
        .eq("id_viagem", id_viagem)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Viagem não encontrada."
        )

    supabase.table("viagem")\
        .delete()\
        .eq("id_viagem", id_viagem)\
        .execute()

    return {
        "mensagem": "Viagem excluída com sucesso."
    }


# ==========================================
# VEÍCULOS
# ==========================================

@app.post("/veiculos", status_code=status.HTTP_201_CREATED)
def criar_veiculo(veiculo: schemas.VeiculoCreate):

    usuario = supabase.table("usuario")\
        .select("id_usuario, nome")\
        .eq("id_usuario", veiculo.id_usuario)\
        .execute()

    if not usuario.data:
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado."
        )

    dados = veiculo.model_dump()

    resposta = supabase.table("veiculo")\
        .insert(dados)\
        .execute()

    return {
        **resposta.data[0],
        "nome_usuario": usuario.data[0]["nome"]
    }


@app.get("/veiculos")
def listar_veiculos():

    resposta = supabase.table("veiculo")\
        .select("id_veiculo, id_usuario, placa, modelo, cor, ano")\
        .execute()

    resultado = []

    for veiculo in resposta.data:

        usuario = supabase.table("usuario")\
            .select("nome")\
            .eq("id_usuario", veiculo["id_usuario"])\
            .execute()

        veiculo["nome_usuario"] = (
            usuario.data[0]["nome"] if usuario.data else None
        )

        resultado.append(veiculo)

    return resultado


@app.get("/veiculos/{id_veiculo}")
def buscar_veiculo(id_veiculo: int):

    resposta = supabase.table("veiculo")\
        .select("*")\
        .eq("id_veiculo", id_veiculo)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Veículo não encontrado."
        )

    veiculo = resposta.data[0]

    usuario = supabase.table("usuario")\
        .select("nome")\
        .eq("id_usuario", veiculo["id_usuario"])\
        .execute()

    veiculo["nome_usuario"] = (
        usuario.data[0]["nome"] if usuario.data else None
    )

    return veiculo


@app.put("/veiculos/{id_veiculo}")
def atualizar_veiculo(
    id_veiculo: int,
    veiculo: schemas.VeiculoCreate
):

    usuario = supabase.table("usuario")\
        .select("id_usuario")\
        .eq("id_usuario", veiculo.id_usuario)\
        .execute()

    if not usuario.data:
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado."
        )

    resposta = supabase.table("veiculo")\
        .update(veiculo.model_dump())\
        .eq("id_veiculo", id_veiculo)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Veículo não encontrado."
        )

    return resposta.data[0]


@app.delete("/veiculos/{id_veiculo}")
def excluir_veiculo(id_veiculo: int):

    resposta = supabase.table("veiculo")\
        .delete()\
        .eq("id_veiculo", id_veiculo)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Veículo não encontrado."
        )

    return {
        "mensagem": "Veículo excluído com sucesso."
    }


# ==========================================
# SERVIÇOS DE EMERGÊNCIA
# ==========================================

@app.post("/servicos-emergencia", status_code=status.HTTP_201_CREATED)
def criar_servico_emergencia(servico: dict):

    resposta = supabase.table("servico_emergencia")\
        .insert(servico)\
        .execute()

    return resposta.data


@app.get("/servicos-emergencia")
def listar_servicos_emergencia():

    resposta = supabase.table("servico_emergencia")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/servicos-emergencia/{id_servico}")
def buscar_servico_emergencia(id_servico: int):

    resposta = supabase.table("servico_emergencia")\
        .select("*")\
        .eq("id_servico", id_servico)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Serviço de emergência não encontrado."
        )

    return resposta.data[0]


# ==========================================
# CONTATOS DE CONFIANÇA
# ==========================================

@app.post("/contatos-confianca", status_code=status.HTTP_201_CREATED)
def criar_contato_confianca(contato: dict):

    resposta = supabase.table("contato_confianca")\
        .insert(contato)\
        .execute()

    return resposta.data


@app.get("/contatos-confianca")
def listar_contatos_confianca():

    resposta = supabase.table("contato_confianca")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/contatos-confianca/{id_contato}")
def buscar_contato_confianca(id_contato: int):

    resposta = supabase.table("contato_confianca")\
        .select("*")\
        .eq("id_contato", id_contato)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Contato de confiança não encontrado."
        )

    return resposta.data[0]


@app.put("/contatos-confianca/{id_contato}")
def atualizar_contato_confianca(
    id_contato: int,
    contato: dict
):

    existente = supabase.table("contato_confianca")\
        .select("id_contato")\
        .eq("id_contato", id_contato)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Contato de confiança não encontrado."
        )

    resposta = supabase.table("contato_confianca")\
        .update(contato)\
        .eq("id_contato", id_contato)\
        .execute()

    return resposta.data[0]


@app.delete("/contatos-confianca/{id_contato}")
def excluir_contato_confianca(id_contato: int):

    existente = supabase.table("contato_confianca")\
        .select("id_contato")\
        .eq("id_contato", id_contato)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Contato de confiança não encontrado."
        )

    supabase.table("contato_confianca")\
        .delete()\
        .eq("id_contato", id_contato)\
        .execute()

    return {
        "mensagem": "Contato de confiança excluído com sucesso."
    }


# ==========================================
# CONTATOS DE ALERTA
# ==========================================

@app.post("/contatos-alerta", status_code=status.HTTP_201_CREATED)
def criar_contato_alerta(contato: dict):

    existente = supabase.table("contato_alerta")\
        .select("*")\
        .eq("id_contato", contato["id_contato"])\
        .eq("id_alerta", contato["id_alerta"])\
        .execute()

    if existente.data:
        raise HTTPException(
            status_code=400,
            detail="Este contato já está vinculado a este alerta."
        )

    resposta = supabase.table("contato_alerta")\
        .insert(contato)\
        .execute()

    return resposta.data[0]


@app.get("/contatos-alerta")
def listar_contatos_alerta():

    resposta = supabase.table("contato_alerta")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/contatos-alerta/{id_contato}/{id_alerta}")
def buscar_contato_alerta(
    id_contato: int,
    id_alerta: int
):

    resposta = supabase.table("contato_alerta")\
        .select("*")\
        .eq("id_contato", id_contato)\
        .eq("id_alerta", id_alerta)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Vínculo entre contato e alerta não encontrado."
        )

    return resposta.data[0]


@app.put("/contatos-alerta/{id_contato}/{id_alerta}")
def atualizar_contato_alerta(
    id_contato: int,
    id_alerta: int,
    dados: dict
):

    existente = supabase.table("contato_alerta")\
        .select("*")\
        .eq("id_contato", id_contato)\
        .eq("id_alerta", id_alerta)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Vínculo entre contato e alerta não encontrado."
        )

    novo_id_alerta = dados.get("id_alerta")

    if novo_id_alerta is None:
        raise HTTPException(
            status_code=400,
            detail="O novo id_alerta é obrigatório."
        )

    resposta = supabase.table("contato_alerta")\
        .update({"id_alerta": novo_id_alerta})\
        .eq("id_contato", id_contato)\
        .eq("id_alerta", id_alerta)\
        .execute()

    return resposta.data[0]


@app.delete("/contatos-alerta/{id_contato}/{id_alerta}")
def excluir_contato_alerta(
    id_contato: int,
    id_alerta: int
):

    existente = supabase.table("contato_alerta")\
        .select("*")\
        .eq("id_contato", id_contato)\
        .eq("id_alerta", id_alerta)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Vínculo entre contato e alerta não encontrado."
        )

    supabase.table("contato_alerta")\
        .delete()\
        .eq("id_contato", id_contato)\
        .eq("id_alerta", id_alerta)\
        .execute()

    return {
        "mensagem": "Vínculo contato-alerta excluído com sucesso."
    }

# ==========================================
# OCORRÊNCIAS
# ==========================================

@app.post("/ocorrencias", status_code=status.HTTP_201_CREATED)
def criar_ocorrencia(ocorrencia: dict):

    resposta = supabase.table("ocorrencias")\
        .insert(ocorrencia)\
        .execute()

    return resposta.data[0]


@app.get("/ocorrencias")
def listar_ocorrencias():

    resposta = supabase.table("ocorrencias")\
        .select("*")\
        .execute()

    return resposta.data

# ==========================================
# AGENTES DE TRÂNSITO
# ==========================================

@app.post("/agentes-transito", status_code=status.HTTP_201_CREATED)
def criar_agente_transito(agente: schemas.AgenteTransitoCreate):

    resposta = supabase.table("agente_transito")\
        .insert(agente.model_dump(exclude_none=True))\
        .execute()

    return resposta.data[0]


@app.get("/agentes-transito")
def listar_agentes_transito():

    resposta = supabase.table("agente_transito")\
        .select("*")\
        .execute()

    return resposta.data


# ==========================================
# PRODUTOS
# ==========================================

@app.post("/produtos", status_code=status.HTTP_201_CREATED)
def criar_produto(produto: schemas_gestao.ProdutoCreate):

    dados = produto.model_dump()
    dados["status"] = True

    resposta = supabase.table("produtos")\
        .insert(dados)\
        .execute()

    return resposta.data[0]


@app.get("/produtos")
def listar_produtos():

    resposta = supabase.table("produtos")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/produtos/{id_produto}")
def buscar_produto(id_produto: int):

    resposta = supabase.table("produtos")\
        .select("*")\
        .eq("id_produto", id_produto)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )

    return resposta.data[0]


@app.put("/produtos/{id_produto}")
def atualizar_produto(
    id_produto: int,
    produto: schemas_gestao.ProdutoCreate
):

    existente = supabase.table("produtos")\
        .select("id_produto")\
        .eq("id_produto", id_produto)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )

    dados = produto.model_dump()

    resposta = supabase.table("produtos")\
        .update(dados)\
        .eq("id_produto", id_produto)\
        .execute()

    return resposta.data[0]


@app.delete("/produtos/{id_produto}")
def excluir_produto(id_produto: int):

    existente = supabase.table("produtos")\
        .select("id_produto")\
        .eq("id_produto", id_produto)\
        .execute()

    if not existente.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )

    supabase.table("produtos")\
        .delete()\
        .eq("id_produto", id_produto)\
        .execute()

    return {
        "mensagem": "Produto excluído com sucesso."
    }


# ==========================================
# VENDAS
# ==========================================

@app.post("/vendas", status_code=status.HTTP_201_CREATED)
def criar_venda(venda: schemas_gestao.VendaCreate):

    dados = venda.model_dump(
        mode="json",
        exclude_none=True
    )

    dados["status_venda"] = "aberta"
    dados["valor_total"] = 0

    resposta = supabase.table("vendas")\
        .insert(dados)\
        .execute()

    return resposta.data[0]


@app.get("/vendas")
def listar_vendas():

    resposta = supabase.table("vendas")\
        .select("*")\
        .execute()

    return resposta.data


@app.get("/vendas/{id_venda}")
def buscar_venda(id_venda: int):

    resposta = supabase.table("vendas")\
        .select("*")\
        .eq("id_venda", id_venda)\
        .execute()

    if not resposta.data:
        raise HTTPException(
            status_code=404,
            detail="Venda não encontrada."
        )

    return resposta.data[0]


# ==========================================
# ITENS DE VENDA
# ==========================================

@app.post(
    "/vendas/{id_venda}/itens",
    status_code=status.HTTP_201_CREATED
)
def adicionar_item_venda(
    id_venda: int,
    item: schemas_gestao.ItemVendaCreate
):

    venda = supabase.table("vendas")\
        .select("*")\
        .eq("id_venda", id_venda)\
        .execute()

    if not venda.data:
        raise HTTPException(
            status_code=404,
            detail="Venda não encontrada."
        )

    produto = supabase.table("produtos")\
        .select("*")\
        .eq("id_produto", item.id_produto)\
        .execute()

    if not produto.data:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado."
        )

    dados_produto = produto.data[0]

    preco = dados_produto["preco"]
    subtotal = preco * item.quantidade

    dados_item = {
        "id_venda": id_venda,
        "id_produto": item.id_produto,
        "quantidade": item.quantidade,
        "preco_unitario": preco,
        "subtotal": subtotal
    }

    resposta = supabase.table("itens_venda")\
        .insert(dados_item)\
        .execute()

    return resposta.data[0]


@app.get("/vendas/{id_venda}/itens")
def listar_itens_venda(id_venda: int):

    venda = supabase.table("vendas")\
        .select("id_venda")\
        .eq("id_venda", id_venda)\
        .execute()

    if not venda.data:
        raise HTTPException(
            status_code=404,
            detail="Venda não encontrada."
        )

    resposta = supabase.table("itens_venda")\
        .select("*")\
        .eq("id_venda", id_venda)\
        .execute()

    return resposta.data
