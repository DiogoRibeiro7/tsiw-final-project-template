"""Tabelas iniciais: utilizadores e tarefas.

Revision ID: 0001
Revises:
Create Date: 2026-12-07
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

JSONB_OU_JSON = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    op.create_table(
        "utilizadores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hash_palavra_passe", sa.String(length=255), nullable=False),
        sa.Column("papel", sa.String(length=20), nullable=False, server_default="utilizador"),
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_utilizadores_email", "utilizadores", ["email"], unique=True)
    op.create_table(
        "tarefas",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tipo", sa.String(length=100), nullable=False),
        sa.Column("parametros", JSONB_OU_JSON, nullable=False, server_default=sa.text("'{}'")),
        sa.Column("estado", sa.String(length=20), nullable=False, server_default="pendente"),
        sa.Column("tentativas", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_tentativas", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("resultado", JSONB_OU_JSON, nullable=True),
        sa.Column("erro", sa.Text(), nullable=True),
        sa.Column("chave_idempotencia", sa.String(length=100), nullable=True),
        sa.Column("dono_id", sa.Integer(), sa.ForeignKey("utilizadores.id"), nullable=False),
        sa.Column(
            "criada_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "atualizada_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("chave_idempotencia"),
    )
    op.create_index("ix_tarefas_estado", "tarefas", ["estado"])


def downgrade() -> None:
    op.drop_index("ix_tarefas_estado", table_name="tarefas")
    op.drop_table("tarefas")
    op.drop_index("ix_utilizadores_email", table_name="utilizadores")
    op.drop_table("utilizadores")
