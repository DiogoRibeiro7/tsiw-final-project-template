from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.dependencias import exigir_papel, utilizador_atual
from app.api.esquemas import (
    NovaTarefa,
    NovoUtilizador,
    PedidoToken,
    RespostaToken,
    TarefaSaida,
    UtilizadorSaida,
)
from app.db import obter_sessao
from app.models import Utilizador
from app.repositories import tarefas as repo_tarefas
from app.repositories import utilizadores as repo_utilizadores
from app.services import seguranca
from app.services import tarefas as servico_tarefas

router = APIRouter(prefix="/api/v1")


@router.get("/saude")
def saude() -> dict:
    return {"estado": "ok"}


@router.post("/auth/token", response_model=RespostaToken)
def token(pedido: PedidoToken, sessao: Session = Depends(obter_sessao)) -> RespostaToken:
    utilizador = repo_utilizadores.por_email(sessao, pedido.email)
    if utilizador is None or not seguranca.verificar(
        pedido.palavra_passe, utilizador.hash_palavra_passe
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais inválidas")
    return RespostaToken(access_token=seguranca.emitir_token(utilizador.id, utilizador.papel))


@router.get("/utilizadores/eu", response_model=UtilizadorSaida)
def eu(utilizador: Utilizador = Depends(utilizador_atual)) -> Utilizador:
    return utilizador


@router.post("/utilizadores", response_model=UtilizadorSaida, status_code=status.HTTP_201_CREATED)
def criar_utilizador(
    novo: NovoUtilizador,
    sessao: Session = Depends(obter_sessao),
    _: Utilizador = Depends(exigir_papel("administrador")),
) -> Utilizador:
    if repo_utilizadores.por_email(sessao, novo.email) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email já registado")
    return repo_utilizadores.criar(
        sessao, novo.email, seguranca.gerar_hash(novo.palavra_passe), novo.papel
    )


@router.post("/tarefas", response_model=TarefaSaida, status_code=status.HTTP_201_CREATED)
def criar_tarefa(
    nova: NovaTarefa,
    resposta: Response,
    sessao: Session = Depends(obter_sessao),
    utilizador: Utilizador = Depends(utilizador_atual),
):
    try:
        tarefa, criada = servico_tarefas.criar(
            sessao, utilizador.id, nova.tipo, nova.parametros, nova.chave_idempotencia
        )
    except servico_tarefas.TipoDesconhecido:
        raise HTTPException(422, f"Tipo desconhecido: {nova.tipo}") from None
    if not criada:
        resposta.status_code = status.HTTP_200_OK
    return tarefa


@router.get("/tarefas", response_model=list[TarefaSaida])
def listar_tarefas(
    sessao: Session = Depends(obter_sessao), utilizador: Utilizador = Depends(utilizador_atual)
):
    dono = None if utilizador.papel == "administrador" else utilizador.id
    return repo_tarefas.listar(sessao, dono)


@router.get("/tarefas/{tarefa_id}", response_model=TarefaSaida)
def obter_tarefa(
    tarefa_id: int,
    sessao: Session = Depends(obter_sessao),
    utilizador: Utilizador = Depends(utilizador_atual),
):
    tarefa = repo_tarefas.por_id(sessao, tarefa_id)
    if tarefa is None or (utilizador.papel != "administrador" and tarefa.dono_id != utilizador.id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tarefa não encontrada")
    return tarefa
