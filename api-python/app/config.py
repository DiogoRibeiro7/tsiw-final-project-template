"""Configuration read from environment variables (see .env.example in the root)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

# Contract shared with the worker. By default, contract/task_types.json in the repository root.
TASK_TYPES_FILE = Path(
    os.environ.get(
        "TASK_TYPES_FILE",
        Path(__file__).resolve().parents[2] / "contract" / "task_types.json",
    )
)


@dataclass(frozen=True)
class Config:
    database_url: str
    secret_key: str
    token_minutes: int
    task_types: frozenset[str]


def normalize_url(url: str) -> str:
    """Accepts postgresql://, the format of the .env shared with the JavaScript API."""
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def load() -> Config:
    return Config(
        database_url=normalize_url(os.environ.get("DATABASE_URL", "sqlite:///./local.db")),
        secret_key=os.environ.get("SECRET_KEY", "for-local-development-only-change-me"),
        token_minutes=int(os.environ.get("TOKEN_MINUTES", "60")),
        task_types=frozenset(json.loads(TASK_TYPES_FILE.read_text(encoding="utf-8"))["types"]),
    )


config = load()
