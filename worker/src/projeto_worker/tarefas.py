"""Reserva segura entre vários workers e execução com retries."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from projeto_worker.executores import EXECUTORES
from projeto_worker.modelo import Tarefa


def reservar_proxima(sessao: Session) -> Tarefa | None:
    """Reserva a tarefa pendente mais antiga.

    Em PostgreSQL, FOR UPDATE SKIP LOCKED garante que dois workers nunca reservam
    a mesma tarefa. Em SQLite (testes locais) a cláusula é ignorada.
    """
    consulta = (
        select(Tarefa)
        .where(Tarefa.estado == "pendente")
        .order_by(Tarefa.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    tarefa = sessao.scalar(consulta)
    if tarefa is None:
        sessao.rollback()
        return None
    tarefa.estado = "em_curso"
    tarefa.tentativas += 1
    sessao.commit()
    return tarefa


def processar_uma(sessao: Session) -> bool:
    """Reserva e executa uma tarefa pendente. Devolve False se não havia nenhuma."""
    tarefa = reservar_proxima(sessao)
    if tarefa is None:
        return False
    try:
        executor = EXECUTORES[tarefa.tipo]
        tarefa.resultado = executor(tarefa.parametros or {})
        tarefa.estado = "concluida"
        tarefa.erro = None
    except Exception as erro:  # noqa: BLE001 - o erro fica registado na tarefa
        tarefa.erro = f"{type(erro).__name__}: {erro}"
        tarefa.estado = "pendente" if tarefa.tentativas < tarefa.max_tentativas else "falhada"
    sessao.commit()
    return True
