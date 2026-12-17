"""Configuração lida de variáveis de ambiente (ver .env.example na raiz)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

# Contrato partilhado com o worker. Por omissão, contrato/tipos_tarefa.json na raiz do repositório.
FICHEIRO_TIPOS = Path(
    os.environ.get(
        "FICHEIRO_TIPOS_TAREFA",
        Path(__file__).resolve().parents[2] / "contrato" / "tipos_tarefa.json",
    )
)


@dataclass(frozen=True)
class Configuracao:
    database_url: str
    chave_secreta: str
    minutos_token: int
    tipos_tarefa: frozenset[str]


def normalizar_url(url: str) -> str:
    """Aceita postgresql://, o formato do .env partilhado com a API em JavaScript."""
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def carregar() -> Configuracao:
    return Configuracao(
        database_url=normalizar_url(os.environ.get("DATABASE_URL", "sqlite:///./local.db")),
        chave_secreta=os.environ.get("CHAVE_SECRETA", "apenas-para-desenvolvimento-mudar"),
        minutos_token=int(os.environ.get("MINUTOS_TOKEN", "60")),
        tipos_tarefa=frozenset(json.loads(FICHEIRO_TIPOS.read_text(encoding="utf-8"))["tipos"]),
    )


config = carregar()
