
from pydantic import BaseModel, Field
from datetime import date


# ==========================================
# PRODUTOS
# ==========================================

class ProdutoCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=150)
    descricao: str | None = None
    preco: float = Field(gt=0)
    estoque: int = Field(ge=0)


class ProdutoResponse(BaseModel):
    id_produto: int
    nome: str
    descricao: str | None = None
    preco: float
    estoque: int
    status: bool


# ==========================================
# VENDAS
# ==========================================

class VendaCreate(BaseModel):
    data_venda: date
    forma_pagamento: str | None = None


class VendaResponse(BaseModel):
    id_venda: int
    data_venda: str
    status_venda: str
    forma_pagamento: str | None = None
    valor_total: float | None = None


# ==========================================
# ITENS DE VENDA
# ==========================================

class ItemVendaCreate(BaseModel):
    id_produto: int = Field(gt=0)
    quantidade: int = Field(gt=0)


class ItemVendaResponse(BaseModel):
    id_item: int
    id_venda: int
    id_produto: int
    quantidade: int
    preco_unitario: float
    subtotal: float
