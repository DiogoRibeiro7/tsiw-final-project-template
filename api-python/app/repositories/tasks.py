from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Task


def by_id(session: Session, task_id: int) -> Task | None:
    return session.get(Task, task_id)


def by_key(session: Session, owner_id: int, key: str) -> Task | None:
    """The task that this owner created with this idempotency key, if there is one."""
    return session.scalar(
        select(Task).where(Task.owner_id == owner_id, Task.idempotency_key == key)
    )


def list_all(session: Session, owner_id: int | None = None) -> list[Task]:
    query = select(Task).order_by(Task.id)
    if owner_id is not None:
        query = query.where(Task.owner_id == owner_id)
    return list(session.scalars(query))


def create(session: Session, task: Task) -> Task:
    session.add(task)
    session.commit()
    return task
