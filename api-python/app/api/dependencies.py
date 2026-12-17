from __future__ import annotations

from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import User
from app.repositories import users as users_repo
from app.services.security import read_token

_bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    session: Session = Depends(get_session),
) -> User:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or invalid token")
    if credentials is None:
        raise unauthorized
    try:
        payload = read_token(credentials.credentials)
    except jwt.PyJWTError:
        raise unauthorized from None
    user = users_repo.by_id(session, int(payload["sub"]))
    if user is None:
        raise unauthorized
    return user


def require_role(role: str) -> Callable[[User], User]:
    def check(user: User = Depends(current_user)) -> User:
        if user.role != role:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")
        return user

    return check
