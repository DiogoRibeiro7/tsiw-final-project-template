from __future__ import annotations

from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import obter_sessao
from app.models import Utilizador
from app.repositories import utilizadores as repo_utilizadores
from app.services.seguranca import ler_token

_bearer = HTTPBearer(auto_error=False)


def utilizador_atual(
    credenciais: HTTPAuthorizationCredentials | None = Depends(_bearer),
    sessao: Session = Depends(obter_sessao),
) -> Utilizador:
    nao_autorizado = HTTPException(status.HTTP_401_UNAUTHORIZED, "Token em falta ou inválido")
    if credenciais is None:
        raise nao_autorizado
    try:
        dados = ler_token(credenciais.credentials)
    except jwt.PyJWTError:
        raise nao_autorizado from None
    utilizador = repo_utilizadores.por_id(sessao, int(dados["sub"]))
    if utilizador is None:
        raise nao_autorizado
    return utilizador


def exigir_papel(papel: str) -> Callable[[Utilizador], Utilizador]:
    def verificar(utilizador: Utilizador = Depends(utilizador_atual)) -> Utilizador:
        if utilizador.papel != papel:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Sem permissão")
        return utilizador

    return verificar
