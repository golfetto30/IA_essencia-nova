from datetime import date
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ==========================================
# USUÁRIO
# ==========================================
class UsuarioBase(BaseModel):
    nome: str
    email: EmailStr
    tipo_usuario: str
    status: Optional[str] = "ativo"


class UsuarioCreate(UsuarioBase):
    senha: str
    data_cadastro: Optional[date] = None


class UsuarioResponse(UsuarioBase):
    id_usuario: int
    data_cadastro: Optional[date] = None

    # ==========================================
# VEÍCULO
# ==========================================

class VeiculoCreate(BaseModel):
    id_usuario: int
    placa: str
    modelo: str
    cor: str
    ano: int

    class Config:
        extra = "forbid"


class VeiculoResponse(VeiculoCreate):
    id_veiculo: int
    nome_usuario: Optional[str] = None

    # AGENTE DE TRÂNSITO

class AgenteTransitoCreate(BaseModel):
    nome: str
    matricula: str
    orgao: str
    telefone: Optional[str] = None
    email: Optional[EmailStr] = None
    area_atuacao: Optional[str] = None
    status: Optional[str] = "ativo"


class AgenteTransitoResponse(AgenteTransitoCreate):
    id_agente: int