"""Alembic environment. Uses the models in app.models for autogenerate and alembic check."""

from logging.config import fileConfig

from alembic import context

from app import models  # noqa: F401 - registers the tables in the metadata
from app.db import Base, engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

target = Base.metadata


def run_offline() -> None:
    context.configure(url=str(engine.url), target_metadata=target, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online() -> None:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
