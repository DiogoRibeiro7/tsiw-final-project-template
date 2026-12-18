"""Idempotent creation of tasks. The worker (worker/ folder) runs them."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import config
from app.models import Task
from app.repositories import tasks as repo


class UnknownTaskType(ValueError):
    pass


def create(
    session: Session, owner_id: int, task_type: str, parameters: dict, key: str | None
) -> tuple[Task, bool]:
    """Creates the task. With a key that the same owner already used, it returns that task.

    The key belongs to its owner, so a key used by another user never gives access to
    that user's task.

    Returns (task, created_now).
    """
    if task_type not in config.task_types:
        raise UnknownTaskType(task_type)
    if key:
        existing = repo.by_key(session, owner_id, key)
        if existing is not None:
            return existing, False
    task = Task(type=task_type, parameters=parameters, idempotency_key=key, owner_id=owner_id)
    try:
        return repo.create(session, task), True
    except IntegrityError:
        session.rollback()
        if key is None:
            raise
        # Two simultaneous requests with the same key: the first one stays.
        return repo.by_key(session, owner_id, key), False
