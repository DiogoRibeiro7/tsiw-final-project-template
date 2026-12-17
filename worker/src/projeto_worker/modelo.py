"""Mapeamento da tabela tarefas, só com as colunas que o worker usa.

O worker não cria nem altera tabelas: as migrações pertencem à API escolhida.
A tabela só é criada a partir deste modelo nos testes locais com SQLite.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

JSONB_OU_JSON = JSON().with_variant(JSONB(), "postgresql")


def agora() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class Tarefa(Base):
    __tablename__ = "tarefas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tipo: Mapped[str] = mapped_column(String(100))
    parametros: Mapped[dict] = mapped_column(JSONB_OU_JSON, default=dict)
    estado: Mapped[str] = mapped_column(String(20), default="pendente")
    tentativas: Mapped[int] = mapped_column(Integer, default=0)
    max_tentativas: Mapped[int] = mapped_column(Integer, default=3)
    resultado: Mapped[dict | None] = mapped_column(JSONB_OU_JSON, nullable=True)
    erro: Mapped[str | None] = mapped_column(Text, nullable=True)
    atualizada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, onupdate=agora
    )
