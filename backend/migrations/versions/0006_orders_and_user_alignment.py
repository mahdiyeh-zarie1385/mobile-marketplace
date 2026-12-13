"""orders, order_items and user schema alignment (ADR-0008, DATABASE-DESIGN.md §5)

Revision ID: 0006_orders_and_user_alignment
Revises: 0005_add_product_discount
Create Date: 2026-12-13
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0006_orders_and_user_alignment"
down_revision: Union[str, None] = "0005_add_product_discount"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("full_name", sa.String(length=200), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "seller_id",
                sa.String(length=36),
                sa.ForeignKey(
                    "seller_profiles.id", name="fk_users_seller_id_seller_profiles"
                ),
                nullable=True,
            )
        )

    op.create_table(
        "orders",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("buyer_user_id", sa.String(length=36), nullable=False),
        sa.Column("buyer_name", sa.String(length=80), nullable=False),
        sa.Column("buyer_phone", sa.String(length=20), nullable=False),
        sa.Column("buyer_address", sa.String(length=300), nullable=False),
        sa.Column(
            "postal_code", sa.String(length=20), nullable=False, server_default="1111111111"
        ),
        sa.Column("total_amount", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["buyer_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_orders_buyer_user_id"), "orders", ["buyer_user_id"], unique=False
    )
    op.create_index(op.f("ix_orders_status"), "orders", ["status"], unique=False)
    op.create_index(
        "ix_orders_status_created_at", "orders", ["status", "created_at"], unique=False
    )

    op.create_table(
        "order_items",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("order_id", sa.String(length=36), nullable=False),
        sa.Column("product_id", sa.String(length=36), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("seller_name", sa.String(length=100), nullable=False),
        sa.Column("color", sa.String(length=60), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_order_items_order_id"), "order_items", ["order_id"], unique=False
    )

    op.create_index(
        "ix_products_status_discount",
        "products",
        ["status", "discount_price_minor_units"],
        unique=False,
    )
    op.create_index(
        "ix_products_seller_status", "products", ["seller_profile_id", "status"], unique=False
    )
    # products(category) already indexed in revision 0003.


def downgrade() -> None:
    op.drop_index("ix_products_seller_status", table_name="products")
    op.drop_index("ix_products_status_discount", table_name="products")
    op.drop_index(op.f("ix_order_items_order_id"), table_name="order_items")
    op.drop_table("order_items")
    op.drop_index("ix_orders_status_created_at", table_name="orders")
    op.drop_index(op.f("ix_orders_status"), table_name="orders")
    op.drop_index(op.f("ix_orders_buyer_user_id"), table_name="orders")
    op.drop_table("orders")
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("seller_id")
        batch_op.drop_column("full_name")
