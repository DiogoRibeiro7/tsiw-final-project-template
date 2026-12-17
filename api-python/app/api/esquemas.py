"""Esquemas de entrada e saída da API (aparecem na especificação OpenAPI)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PedidoToken(BaseModel):
    email: str
    palavra_passe: str


class RespostaToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


class NovoUtilizador(BaseModel):
    email: str
    palavra_passe: str = Field(min_length=8)
    papel: Literal["administrador", "utilizador"] = "utilizador"


class UtilizadorSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    papel: str


class NovaTarefa(BaseModel):
    tipo: str
    parametros: dict = Field(default_factory=dict)
    chave_idempotencia: str | None = Field(default=None, max_length=100)


class TarefaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tipo: str
    parametros: dict
    estado: str
    tentativas: int
    resultado: dict | None
    erro: str | None
    criada_em: datetime
    atualizada_em: datetime
