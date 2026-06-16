"""historico de status da encomenda

Revision ID: 003
Revises: 002
Create Date: 2026-06-16
"""

from alembic import op
import sqlalchemy as sa


revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint("ck_itens_quantidade_positiva", "itens_encomenda", "quantidade > 0")
    op.create_check_constraint("ck_itens_preco_unitario_positivo", "itens_encomenda", "preco_unitario > 0")
    op.create_table(
        "historico_status_encomenda",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("encomenda_id", sa.Integer(), nullable=False),
        sa.Column("status_anterior", sa.String(length=30), nullable=False),
        sa.Column("status_novo", sa.String(length=30), nullable=False),
        sa.Column("criado_em", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["encomenda_id"], ["encomendas.id"]),
        sa.PrimaryKeyConstraint("id")
    )


def downgrade() -> None:
    op.drop_table("historico_status_encomenda")
    op.drop_constraint("ck_itens_preco_unitario_positivo", "itens_encomenda", type_="check")
    op.drop_constraint("ck_itens_quantidade_positiva", "itens_encomenda", type_="check")
