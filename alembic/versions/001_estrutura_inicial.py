"""estrutura inicial

Revision ID: 001
Revises:
Create Date: 2026-06-16
"""

from alembic import op
import sqlalchemy as sa


revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    status_enum = sa.Enum(
        "rascunho",
        "confirmada",
        "em_preparo",
        "entregue",
        "cancelada",
        name="statusencomenda"
    )

    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=100), nullable=False),
        sa.Column("telefone", sa.String(length=20), nullable=False),
        sa.Column("email", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email")
    )
    op.create_index(op.f("ix_clientes_id"), "clientes", ["id"], unique=False)

    op.create_table(
        "produtos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=100), nullable=False),
        sa.Column("descricao", sa.String(length=255), nullable=True),
        sa.Column("preco", sa.Float(), nullable=False),
        sa.Column("estoque", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id")
    )
    op.create_index(op.f("ix_produtos_id"), "produtos", ["id"], unique=False)

    op.create_table(
        "encomendas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("data_criacao", sa.DateTime(), nullable=True),
        sa.Column("status", status_enum, nullable=True),
        sa.Column("total", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["cliente_id"], ["clientes.id"]),
        sa.PrimaryKeyConstraint("id")
    )
    op.create_index(op.f("ix_encomendas_id"), "encomendas", ["id"], unique=False)

    op.create_table(
        "itens_encomenda",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("encomenda_id", sa.Integer(), nullable=False),
        sa.Column("produto_id", sa.Integer(), nullable=False),
        sa.Column("quantidade", sa.Integer(), nullable=False),
        sa.Column("preco_unitario", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["encomenda_id"], ["encomendas.id"]),
        sa.ForeignKeyConstraint(["produto_id"], ["produtos.id"]),
        sa.PrimaryKeyConstraint("id")
    )
    op.create_index(op.f("ix_itens_encomenda_id"), "itens_encomenda", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_itens_encomenda_id"), table_name="itens_encomenda")
    op.drop_table("itens_encomenda")
    op.drop_index(op.f("ix_encomendas_id"), table_name="encomendas")
    op.drop_table("encomendas")
    op.drop_index(op.f("ix_produtos_id"), table_name="produtos")
    op.drop_table("produtos")
    op.drop_index(op.f("ix_clientes_id"), table_name="clientes")
    op.drop_table("clientes")
    sa.Enum(name="statusencomenda").drop(op.get_bind(), checkfirst=True)
