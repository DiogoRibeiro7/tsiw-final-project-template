"""Integration tests of the API: authentication, roles, tasks and idempotency."""

from conftest import ADMIN, STUDENT, auth_header


def test_health(client):
    assert client.get("/api/v1/health").json() == {"status": "ok"}


def test_wrong_credentials(client):
    response = client.post("/api/v1/auth/token", json={"email": STUDENT[0], "password": "wrong"})
    assert response.status_code == 401


def test_without_token(client):
    assert client.get("/api/v1/tasks").status_code == 401


def test_only_admin_creates_users(client):
    new = {"email": "new@example.com", "password": "12345678"}
    forbidden = client.post("/api/v1/users", json=new, headers=auth_header(client, STUDENT))
    assert forbidden.status_code == 403
    response = client.post("/api/v1/users", json=new, headers=auth_header(client, ADMIN))
    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_task_creation_is_idempotent(client):
    h = auth_header(client, STUDENT)
    request = {"type": "example_experiment", "parameters": {"n": 100}, "idempotency_key": "abc"}
    first = client.post("/api/v1/tasks", json=request, headers=h)
    second = client.post("/api/v1/tasks", json=request, headers=h)
    assert first.status_code == 201
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]


def test_idempotency_key_belongs_to_its_owner(client):
    request = {"type": "example_experiment", "idempotency_key": "shared"}
    mine = client.post("/api/v1/tasks", json=request, headers=auth_header(client, ADMIN))
    theirs = client.post("/api/v1/tasks", json=request, headers=auth_header(client, STUDENT))
    assert mine.status_code == 201
    assert theirs.status_code == 201
    assert mine.json()["id"] != theirs.json()["id"]


def test_unknown_type(client):
    response = client.post(
        "/api/v1/tasks", json={"type": "does_not_exist"}, headers=auth_header(client, STUDENT)
    )
    assert response.status_code == 422


def test_student_cannot_see_tasks_of_others(client):
    task = client.post(
        "/api/v1/tasks", json={"type": "example_experiment"}, headers=auth_header(client, ADMIN)
    ).json()
    response = client.get(f"/api/v1/tasks/{task['id']}", headers=auth_header(client, STUDENT))
    assert response.status_code == 404


def test_openapi_specification(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/v1/tasks" in paths
