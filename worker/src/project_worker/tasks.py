"""Safe claiming across several workers, and execution with retries."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from project_worker.executors import EXECUTORS
from project_worker.model import Task


def claim_next(session: Session) -> Task | None:
    """Claims the oldest pending task.

    In PostgreSQL, FOR UPDATE SKIP LOCKED guarantees that two workers never claim
    the same task. In SQLite (local tests) the clause is ignored.
    """
    query = (
        select(Task)
        .where(Task.status == "pending")
        .order_by(Task.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    task = session.scalar(query)
    if task is None:
        session.rollback()
        return None
    task.status = "running"
    task.attempts += 1
    session.commit()
    return task


def process_one(session: Session) -> bool:
    """Claims and runs one pending task. Returns False if there was none."""
    task = claim_next(session)
    if task is None:
        return False
    try:
        executor = EXECUTORS[task.type]
        task.result = executor(task.parameters or {})
        task.status = "completed"
        task.error = None
    except Exception as error:  # noqa: BLE001 - the error is recorded in the task
        task.error = f"{type(error).__name__}: {error}"
        task.status = "pending" if task.attempts < task.max_attempts else "failed"
    session.commit()
    return True
