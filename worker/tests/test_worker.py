"""Testes do worker com SQLite em memória: execução, retries, falha definitiva e contrato."""

import json
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from projeto_worker import executores
from projeto_worker.modelo import Base, Tarefa
from projeto_worker.tarefas import processar_uma

CONTRATO = Path(__file__).resolve().parents[2] / "contrato" / "tipos_tarefa.json"


@pytest.fixture()
def sessao():
    motor = create_engine("sqlite://")
    Base.metadata.create_all(motor)
    with sessionmaker(bind=motor, expire_on_commit=False)() as s:
        yield s


def _nova(sessao, tipo="experiencia_exemplo", max_tentativas=3):
    tarefa = Tarefa(
        tipo=tipo, parametros={"n": 100, "repeticoes": 2}, max_tentativas=max_tentativas
    )
    sessao.add(tarefa)
    sessao.commit()
    return tarefa


def test_registo_igual_ao_contrato():
    tipos = json.loads(CONTRATO.read_text(encoding="utf-8"))["tipos"]
    assert sorted(executores.EXECUTORES) == sorted(tipos)


def test_sem_tarefas(sessao):
    assert processar_uma(sessao) is False


def test_executa_e_guarda_resultado(sessao):
    tarefa = _nova(sessao)
    assert processar_uma(sessao) is True
    sessao.refresh(tarefa)
    assert tarefa.estado == "concluida"
    assert tarefa.tentativas == 1
    assert len(tarefa.resultado["linhas"]) == 4


def test_retries_ate_falhar(sessao, monkeypatch):
    def avaria(_parametros):
        raise RuntimeError("avaria simulada")

    monkeypatch.setitem(executores.EXECUTORES, "avaria", avaria)
    tarefa = _nova(sessao, tipo="avaria", max_tentativas=2)
    processar_uma(sessao)
    sessao.refresh(tarefa)
    assert tarefa.estado == "pendente"
    processar_uma(sessao)
    sessao.refresh(tarefa)
    assert tarefa.estado == "falhada"
    assert "avaria simulada" in tarefa.erro
