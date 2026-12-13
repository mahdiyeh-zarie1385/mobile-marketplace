"""Red tests for order persistence and buyer scoping."""

from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.infrastructure.database import Base
from app.modules.identity.domain.user import User
from app.modules.identity.domain.value_objects import Email
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from app.modules.orders.domain.order import build_order
from app.modules.orders.infrastructure.sqlalchemy_order_repository import (
    SqlAlchemyOrderRepository,
)


@pytest.fixture()
def session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db


def order_for(buyer_id: object, title: str = "قاب گوشی"):
    return build_order(
        buyer_user_id=buyer_id,
        buyer_name="علی خریدار",
        buyer_phone="09123456789",
        buyer_address="تهران، خیابان آزادی ۱۲",
        items=[
            {
                "product_id": None,
                "title": title,
                "seller_name": "فروشگاه علی",
                "color": "مشکی",
                "quantity": 1,
                "unit_price": 19999,
            }
        ],
    )


def test_add_and_read_order_with_items(session: Session) -> None:
    users = SqlAlchemyUserRepository(session)
    buyer = users.add(User.register(Email("buyer@example.com"), "hash"))
    orders = SqlAlchemyOrderRepository(session)

    saved = orders.add(order_for(buyer.id))
    found = orders.get_by_id(saved.id)

    assert found is not None
    assert found.buyer_user_id == buyer.id
    assert found.items[0].title == "قاب گوشی"
    assert found.total_amount == 19999


def test_list_orders_is_buyer_scoped(session: Session) -> None:
    users = SqlAlchemyUserRepository(session)
    buyer_a = users.add(User.register(Email("a@example.com"), "hash"))
    buyer_b = users.add(User.register(Email("b@example.com"), "hash"))
    orders = SqlAlchemyOrderRepository(session)
    orders.add(order_for(buyer_a.id, "سفارش الف"))
    orders.add(order_for(buyer_b.id, "سفارش ب"))

    mine = orders.list_by_buyer(buyer_a.id, 10, 0)

    assert len(mine) == 1
    assert mine[0].items[0].title == "سفارش الف"
    assert orders.count_by_buyer(buyer_b.id) == 1
    assert orders.count_all() == 2
