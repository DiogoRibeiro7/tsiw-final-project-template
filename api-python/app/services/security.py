"""Passwords (scrypt from the standard library) and JWT tokens."""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import UTC, datetime, timedelta

import jwt

from app.config import config

_N, _R, _P = 2**14, 8, 1


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.scrypt(password.encode(), salt=salt, n=_N, r=_R, p=_P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt, expected = stored.split("$")
    except ValueError:
        return False
    derived = hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p)
    )
    return hmac.compare_digest(derived.hex(), expected)


def issue_token(user_id: int, role: str) -> str:
    expires = datetime.now(UTC) + timedelta(minutes=config.token_minutes)
    payload = {"sub": str(user_id), "role": role, "exp": expires}
    return jwt.encode(payload, config.secret_key, algorithm="HS256")


def read_token(token: str) -> dict:
    """Returns the content of the token, or raises jwt.PyJWTError if it is invalid or expired."""
    return jwt.decode(token, config.secret_key, algorithms=["HS256"])
