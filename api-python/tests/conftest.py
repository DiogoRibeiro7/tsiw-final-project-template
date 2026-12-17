"""Preparação dos testes.

Por omissão usa SQLite num ficheiro temporário. Na CI, DATABASE_URL aponta para PostgreSQL.
"""

import os
import tempfile

if "DATABASE_URL" not in os.environ:
    _ficheiro = os.path.join(tempfile.mkdtemp(), "testes.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{_ficheiro}"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import models  # noqa: E402,F401
from app.db import Base, SessaoLocal, motor  # noqa: E402
from app.main import app  # noqa: E402
from app.repositories import utilizadores as repo  # noqa: E402
from app.services.seguranca import gerar_hash  # noqa: E402

ADMIN = ("admin@exemplo.pt", "palavra-passe-admin")
ALUNO = ("aluno@exemplo.pt", "palavra-passe-aluno")


@pytest.fixture()
def sessao():
    Base.metadata.drop_all(motor)
    Base.metadata.create_all(motor)
    with SessaoLocal() as s:
        repo.criar(s, ADMIN[0], gerar_hash(ADMIN[1]), "administrador")
        repo.criar(s, ALUNO[0], gerar_hash(ALUNO[1]), "utilizador")
        yield s


@pytest.fixture()
def cliente(sessao):
    return TestClient(app)


def cabecalho(cliente, credenciais):
    resposta = cliente.post(
        "/api/v1/auth/token", json={"email": credenciais[0], "palavra_passe": credenciais[1]}
    )
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}
