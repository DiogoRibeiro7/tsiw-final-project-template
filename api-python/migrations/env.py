"""Ambiente do Alembic. Usa os modelos de app.models para o autogenerate e o alembic check."""

from logging.config import fileConfig

from alembic import context

from app import models  # noqa: F401 - regista as tabelas no metadata
from app.db import Base, motor

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

alvo = Base.metadata


def correr_offline() -> None:
    context.configure(url=str(motor.url), target_metadata=alvo, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def correr_online() -> None:
    with motor.connect() as ligacao:
        context.configure(connection=ligacao, target_metadata=alvo)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    correr_offline()
else:
    correr_online()
