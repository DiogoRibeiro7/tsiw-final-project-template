from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Tarefa


def por_id(sessao: Session, tarefa_id: int) -> Tarefa | None:
    return sessao.get(Tarefa, tarefa_id)


def por_chave(sessao: Session, chave: str) -> Tarefa | None:
    return sessao.scalar(select(Tarefa).where(Tarefa.chave_idempotencia == chave))


def listar(sessao: Session, dono_id: int | None = None) -> list[Tarefa]:
    consulta = select(Tarefa).order_by(Tarefa.id)
    if dono_id is not None:
        consulta = consulta.where(Tarefa.dono_id == dono_id)
    return list(sessao.scalars(consulta))


def criar(sessao: Session, tarefa: Tarefa) -> Tarefa:
    sessao.add(tarefa)
    sessao.commit()
    return tarefa
