"""create seller_profiles table

Revision ID: 0002_create_seller_profiles
Revises: 0001_create_users
Create Date: 2026-11-26
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_create_seller_profiles"
down_revision: Union[str, None] = "0001_create_users"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "seller_profiles",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("shop_name", sa.String(length=100), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("bio", sa.String(length=1000), nullable=False),
        sa.Column("contact_info", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        op.f("ix_seller_profiles_user_id"), "seller_profiles", ["user_id"], unique=True
    )
    op.create_index(
        op.f("ix_seller_profiles_slug"), "seller_profiles", ["slug"], unique=True
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_seller_profiles_slug"), table_name="seller_profiles")
    op.drop_index(op.f("ix_seller_profiles_user_id"), table_name="seller_profiles")
    op.drop_table("seller_profiles")
