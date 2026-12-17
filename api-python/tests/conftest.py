"""Test setup.

By default it uses SQLite in a temporary file. In CI, DATABASE_URL points to PostgreSQL.
"""

import os
import tempfile

if "DATABASE_URL" not in os.environ:
    _file = os.path.join(tempfile.mkdtemp(), "tests.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{_file}"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import models  # noqa: E402,F401
from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.repositories import users as repo  # noqa: E402
from app.services.security import hash_password  # noqa: E402

ADMIN = ("admin@example.com", "admin-password")
STUDENT = ("student@example.com", "student-password")


@pytest.fixture()
def session():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as s:
        repo.create(s, ADMIN[0], hash_password(ADMIN[1]), "admin")
        repo.create(s, STUDENT[0], hash_password(STUDENT[1]), "user")
        yield s


@pytest.fixture()
def client(session):
    return TestClient(app)


def auth_header(client, credentials):
    response = client.post(
        "/api/v1/auth/token", json={"email": credentials[0], "password": credentials[1]}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
