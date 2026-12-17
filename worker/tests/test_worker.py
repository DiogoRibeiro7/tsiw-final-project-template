"""Worker tests with in-memory SQLite: execution, retries, final failure and contract."""

import json
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from project_worker import executors
from project_worker.model import Base, Task
from project_worker.tasks import process_one

CONTRACT = Path(__file__).resolve().parents[2] / "contract" / "task_types.json"


@pytest.fixture()
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as s:
        yield s


def _new(session, task_type="example_experiment", max_attempts=3):
    task = Task(type=task_type, parameters={"n": 100, "repetitions": 2}, max_attempts=max_attempts)
    session.add(task)
    session.commit()
    return task


def test_registry_matches_contract():
    types = json.loads(CONTRACT.read_text(encoding="utf-8"))["types"]
    assert sorted(executors.EXECUTORS) == sorted(types)


def test_no_tasks(session):
    assert process_one(session) is False


def test_runs_and_stores_result(session):
    task = _new(session)
    assert process_one(session) is True
    session.refresh(task)
    assert task.status == "completed"
    assert task.attempts == 1
    assert len(task.result["rows"]) == 4


def test_retries_until_it_fails(session, monkeypatch):
    def breakdown(_parameters):
        raise RuntimeError("simulated breakdown")

    monkeypatch.setitem(executors.EXECUTORS, "breakdown", breakdown)
    task = _new(session, task_type="breakdown", max_attempts=2)
    process_one(session)
    session.refresh(task)
    assert task.status == "pending"
    process_one(session)
    session.refresh(task)
    assert task.status == "failed"
    assert "simulated breakdown" in task.error
