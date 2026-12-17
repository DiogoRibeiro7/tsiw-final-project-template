"""Criação idempotente de tarefas. A execução é feita pelo worker (pasta worker/)."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import config
from app.models import Tarefa
from app.repositories import tarefas as repo


class TipoDesconhecido(ValueError):
    pass


def criar(
    sessao: Session, dono_id: int, tipo: str, parametros: dict, chave: str | None
) -> tuple[Tarefa, bool]:
    """Cria a tarefa. Com a mesma chave de idempotência devolve a existente.

    Devolve (tarefa, criada_agora).
    """
    if tipo not in config.tipos_tarefa:
        raise TipoDesconhecido(tipo)
    if chave:
        existente = repo.por_chave(sessao, chave)
        if existente is not None:
            return existente, False
    tarefa = Tarefa(tipo=tipo, parametros=parametros, chave_idempotencia=chave, dono_id=dono_id)
    try:
        return repo.criar(sessao, tarefa), True
    except IntegrityError:
        # Dois pedidos simultâneos com a mesma chave: fica o primeiro.
        sessao.rollback()
        return repo.por_chave(sessao, chave), False
