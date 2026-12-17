"""Testes de integração da API: autenticação, papéis, tarefas e idempotência."""

from conftest import ADMIN, ALUNO, cabecalho


def test_saude(cliente):
    assert cliente.get("/api/v1/saude").json() == {"estado": "ok"}


def test_credenciais_erradas(cliente):
    resposta = cliente.post(
        "/api/v1/auth/token", json={"email": ALUNO[0], "palavra_passe": "errada"}
    )
    assert resposta.status_code == 401


def test_sem_token(cliente):
    assert cliente.get("/api/v1/tarefas").status_code == 401


def test_so_administrador_cria_utilizadores(cliente):
    novo = {"email": "novo@exemplo.pt", "palavra_passe": "12345678"}
    assert (
        cliente.post(
            "/api/v1/utilizadores", json=novo, headers=cabecalho(cliente, ALUNO)
        ).status_code
        == 403
    )
    resposta = cliente.post("/api/v1/utilizadores", json=novo, headers=cabecalho(cliente, ADMIN))
    assert resposta.status_code == 201
    assert resposta.json()["papel"] == "utilizador"


def test_criar_tarefa_idempotente(cliente):
    h = cabecalho(cliente, ALUNO)
    pedido = {"tipo": "experiencia_exemplo", "parametros": {"n": 100}, "chave_idempotencia": "abc"}
    primeira = cliente.post("/api/v1/tarefas", json=pedido, headers=h)
    segunda = cliente.post("/api/v1/tarefas", json=pedido, headers=h)
    assert primeira.status_code == 201
    assert segunda.status_code == 200
    assert primeira.json()["id"] == segunda.json()["id"]


def test_tipo_desconhecido(cliente):
    resposta = cliente.post(
        "/api/v1/tarefas", json={"tipo": "nao_existe"}, headers=cabecalho(cliente, ALUNO)
    )
    assert resposta.status_code == 422


def test_aluno_nao_ve_tarefas_de_outros(cliente):
    tarefa = cliente.post(
        "/api/v1/tarefas", json={"tipo": "experiencia_exemplo"}, headers=cabecalho(cliente, ADMIN)
    ).json()
    resposta = cliente.get(f"/api/v1/tarefas/{tarefa['id']}", headers=cabecalho(cliente, ALUNO))
    assert resposta.status_code == 404


def test_especificacao_openapi(cliente):
    caminhos = cliente.get("/openapi.json").json()["paths"]
    assert "/api/v1/tarefas" in caminhos
