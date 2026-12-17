"""Modelos da base de dados. Qualquer alteração aqui exige uma migração nova (alembic)."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

# JSONB em PostgreSQL, JSON nos testes com SQLite (ver contrato/README.md).
JSONB_OU_JSON = JSON().with_variant(JSONB(), "postgresql")

PAPEIS = ("administrador", "utilizador")
ESTADOS = ("pendente", "em_curso", "concluida", "falhada")


def agora() -> datetime:
    return datetime.now(UTC)


class Utilizador(Base):
    __tablename__ = "utilizadores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hash_palavra_passe: Mapped[str] = mapped_column(String(255))
    papel: Mapped[str] = mapped_column(
        String(20), default="utilizador", server_default="utilizador"
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, server_default=func.now()
    )


class Tarefa(Base):
    """Tarefa assíncrona. O worker (pasta worker/) executa-a e guarda o resultado ou o erro."""

    __tablename__ = "tarefas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tipo: Mapped[str] = mapped_column(String(100))
    parametros: Mapped[dict] = mapped_column(
        JSONB_OU_JSON, default=dict, server_default=text("'{}'")
    )
    estado: Mapped[str] = mapped_column(
        String(20), default="pendente", server_default="pendente", index=True
    )
    tentativas: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    max_tentativas: Mapped[int] = mapped_column(Integer, default=3, server_default="3")
    resultado: Mapped[dict | None] = mapped_column(JSONB_OU_JSON, nullable=True)
    erro: Mapped[str | None] = mapped_column(Text, nullable=True)
    chave_idempotencia: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    dono_id: Mapped[int] = mapped_column(ForeignKey("utilizadores.id"))
    criada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, server_default=func.now()
    )
    atualizada_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora, onupdate=agora, server_default=func.now()
    )
