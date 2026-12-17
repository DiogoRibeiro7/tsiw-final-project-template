"""Palavras-passe (scrypt da biblioteca padrão) e tokens JWT."""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import UTC, datetime, timedelta

import jwt

from app.config import config

_N, _R, _P = 2**14, 8, 1


def gerar_hash(palavra_passe: str) -> str:
    sal = os.urandom(16)
    derivada = hashlib.scrypt(palavra_passe.encode(), salt=sal, n=_N, r=_R, p=_P)
    return f"scrypt${_N}${_R}${_P}${sal.hex()}${derivada.hex()}"


def verificar(palavra_passe: str, guardado: str) -> bool:
    try:
        _, n, r, p, sal, esperado = guardado.split("$")
    except ValueError:
        return False
    derivada = hashlib.scrypt(
        palavra_passe.encode(), salt=bytes.fromhex(sal), n=int(n), r=int(r), p=int(p)
    )
    return hmac.compare_digest(derivada.hex(), esperado)


def emitir_token(utilizador_id: int, papel: str) -> str:
    expira = datetime.now(UTC) + timedelta(minutes=config.minutos_token)
    dados = {"sub": str(utilizador_id), "papel": papel, "exp": expira}
    return jwt.encode(dados, config.chave_secreta, algorithm="HS256")


def ler_token(token: str) -> dict:
    """Devolve o conteúdo do token ou levanta jwt.PyJWTError se for inválido ou tiver expirado."""
    return jwt.decode(token, config.chave_secreta, algorithms=["HS256"])
