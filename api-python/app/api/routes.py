from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import current_user, require_role
from app.api.schemas import NewTask, NewUser, TaskOut, TokenRequest, TokenResponse, UserOut
from app.db import get_session
from app.models import User
from app.repositories import tasks as tasks_repo
from app.repositories import users as users_repo
from app.services import security
from app.services import tasks as tasks_service

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/auth/token", response_model=TokenResponse)
def token(request: TokenRequest, session: Session = Depends(get_session)) -> TokenResponse:
    user = users_repo.by_email(session, request.email)
    if user is None or not security.verify_password(request.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")
    return TokenResponse(access_token=security.issue_token(user.id, user.role))


@router.get("/users/me", response_model=UserOut)
def me(user: User = Depends(current_user)) -> User:
    return user


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    new: NewUser,
    session: Session = Depends(get_session),
    _: User = Depends(require_role("admin")),
) -> User:
    if users_repo.by_email(session, new.email) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    return users_repo.create(session, new.email, security.hash_password(new.password), new.role)


@router.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    new: NewTask,
    response: Response,
    session: Session = Depends(get_session),
    user: User = Depends(current_user),
):
    try:
        task, created = tasks_service.create(
            session, user.id, new.type, new.parameters, new.idempotency_key
        )
    except tasks_service.UnknownTaskType:
        raise HTTPException(422, f"Unknown type: {new.type}") from None
    if not created:
        response.status_code = status.HTTP_200_OK
    return task


@router.get("/tasks", response_model=list[TaskOut])
def list_tasks(session: Session = Depends(get_session), user: User = Depends(current_user)):
    owner = None if user.role == "admin" else user.id
    return tasks_repo.list_all(session, owner)


@router.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(current_user),
):
    task = tasks_repo.by_id(session, task_id)
    if task is None or (user.role != "admin" and task.owner_id != user.id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    return task
