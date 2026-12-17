from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Utilizador


def por_email(sessao: Session, email: str) -> Utilizador | None:
    return sessao.scalar(select(Utilizador).where(Utilizador.email == email))


def por_id(sessao: Session, utilizador_id: int) -> Utilizador | None:
    return sessao.get(Utilizador, utilizador_id)


def criar(sessao: Session, email: str, hash_palavra_passe: str, papel: str) -> Utilizador:
    utilizador = Utilizador(email=email, hash_palavra_passe=hash_palavra_passe, papel=papel)
    sessao.add(utilizador)
    sessao.commit()
    return utilizador
