"""Ligação à base de dados e sessões."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import config


class Base(DeclarativeBase):
    pass


motor = create_engine(config.database_url, pool_pre_ping=True)
SessaoLocal = sessionmaker(bind=motor, expire_on_commit=False)


def obter_sessao() -> Iterator[Session]:
    sessao = SessaoLocal()
    try:
        yield sessao
    finally:
        sessao.close()
