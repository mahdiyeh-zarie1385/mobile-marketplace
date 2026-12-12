"""add product discount fields

Revision ID: 0005_add_product_discount
Revises: 0004_create_audit_logs
Create Date: 2026-12-11
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005_add_product_discount"
down_revision: Union[str, None] = "0004_create_audit_logs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("discount_price_minor_units", sa.Integer(), nullable=True),
    )
    op.add_column(
        "products",
        sa.Column("discount_currency", sa.String(length=3), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("products", "discount_currency")
    op.drop_column("products", "discount_price_minor_units")
