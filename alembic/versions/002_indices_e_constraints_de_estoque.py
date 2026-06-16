"""indices e constraints de estoque

Revision ID: 002
Revises: 001
Create Date: 2026-06-16
"""

from alembic import op


revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint("ck_produtos_preco_positivo", "produtos", "preco > 0")
    op.create_check_constraint("ck_produtos_estoque_nao_negativo", "produtos", "estoque >= 0")
    op.create_index("ix_produtos_nome", "produtos", ["nome"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_produtos_nome", table_name="produtos")
    op.drop_constraint("ck_produtos_estoque_nao_negativo", "produtos", type_="check")
    op.drop_constraint("ck_produtos_preco_positivo", "produtos", type_="check")
