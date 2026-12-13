"""Red tests for the orders domain aligned with DATABASE-DESIGN.md §5."""

from uuid import uuid4

import pytest

from app.modules.orders.domain.errors import OrderValidationError
from app.modules.orders.domain.order import Order, OrderItem, build_order
from app.modules.identity.domain.value_objects import Email
from app.modules.identity.domain.user import User

BUYER = User.register(Email("buyer@example.com"), "hash")


def item(title: str = "قاب گوشی", quantity: int = 2, unit_price: int = 19999):
    return {
        "product_id": str(uuid4()),
        "title": title,
        "seller_name": "فروشگاه علی",
        "color": "مشکی",
        "quantity": quantity,
        "unit_price": unit_price,
    }


def test_build_order_snapshots_buyer_and_totals() -> None:
    order = build_order(
        buyer_user_id=BUYER.id,
        buyer_name="علی خریدار",
        buyer_phone="09123456789",
        buyer_address="تهران، خیابان آزادی ۱۲",
        items=[item(), item("شارژر", 1, 50000)],
    )

    assert order.buyer_user_id == BUYER.id
    assert order.total_amount == 19999 * 2 + 50000
    assert order.status == "در حال پردازش"
    assert order.postal_code == "1111111111"
    assert order.items[0].title == "قاب گوشی"


@pytest.mark.parametrize(
    "fields",
    [
        {"buyer_name": " ا"},
        {"buyer_phone": "123"},
        {"buyer_address": "کوتاه"},
    ],
)
def test_invalid_buyer_details_are_rejected(fields: dict[str, str]) -> None:
    payload = {
        "buyer_name": "علی خریدار",
        "buyer_phone": "09123456789",
        "buyer_address": "تهران، خیابان آزادی ۱۲",
    }
    payload.update(fields)

    with pytest.raises(OrderValidationError):
        build_order(buyer_user_id=BUYER.id, items=[item()], **payload)


def test_quantity_bounds_are_enforced() -> None:
    with pytest.raises(OrderValidationError):
        build_order(
            buyer_user_id=BUYER.id,
            buyer_name="علی خریدار",
            buyer_phone="09123456789",
            buyer_address="تهران، خیابان آزادی ۱۲",
            items=[item(quantity=0)],
        )


def test_order_item_can_reference_deleted_product() -> None:
    entry = OrderItem(
        id=uuid4(),
        order_id=uuid4(),
        product_id=None,
        title="محصول حذف شده",
        seller_name="فروشگاه قدیمی",
        color="مشکی",
        quantity=1,
        unit_price=10000,
    )

    assert entry.product_id is None
    assert entry.title == "محصول حذف شده"
