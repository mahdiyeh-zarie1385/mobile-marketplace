"""Order aggregate with immutable line-item snapshots (ADR-0008)."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.modules.orders.domain.errors import OrderValidationError

DEFAULT_STATUS = "در حال پردازش"


@dataclass(slots=True)
class OrderItem:
    id: object
    order_id: object
    product_id: object | None
    title: str
    seller_name: str
    color: str
    quantity: int
    unit_price: int


@dataclass(slots=True)
class Order:
    id: object
    buyer_user_id: object
    buyer_name: str
    buyer_phone: str
    buyer_address: str
    postal_code: str
    total_amount: int
    status: str
    created_at: datetime
    items: list[OrderItem] = field(default_factory=list)


def _text(value: object, field_name: str, minimum: int, maximum: int) -> str:
    if not isinstance(value, str):
        raise OrderValidationError(f"{field_name} must be text.")
    cleaned = value.strip()
    if len(cleaned) < minimum or len(cleaned) > maximum:
        raise OrderValidationError(
            f"{field_name} must be between {minimum} and {maximum} characters."
        )
    return cleaned


def build_order(
    buyer_user_id: object,
    buyer_name: str,
    buyer_phone: str,
    buyer_address: str,
    items: list[dict[str, object]],
    postal_code: str = "1111111111",
) -> Order:
    name = _text(buyer_name, "buyer_name", 2, 80)
    phone = _text(buyer_phone, "buyer_phone", 8, 20)
    address = _text(buyer_address, "buyer_address", 8, 300)
    postal = _text(postal_code, "postal_code", 1, 20)

    if not items:
        raise OrderValidationError("An order requires at least one item.")

    order_id = uuid4()
    snapshots: list[OrderItem] = []
    total = 0
    for raw in items:
        quantity = int(raw.get("quantity", 0))
        unit_price = int(raw.get("unit_price", 0))
        if not 1 <= quantity <= 20:
            raise OrderValidationError("Item quantity must be between 1 and 20.")
        if unit_price <= 0:
            raise OrderValidationError("Item unit price must be positive.")
        snapshots.append(
            OrderItem(
                id=uuid4(),
                order_id=order_id,
                product_id=raw.get("product_id"),
                title=_text(raw.get("title"), "title", 1, 200),
                seller_name=_text(raw.get("seller_name"), "seller_name", 1, 100),
                color=_text(raw.get("color"), "color", 1, 60),
                quantity=quantity,
                unit_price=unit_price,
            )
        )
        total += unit_price * quantity

    return Order(
        id=order_id,
        buyer_user_id=buyer_user_id,
        buyer_name=name,
        buyer_phone=phone,
        buyer_address=address,
        postal_code=postal,
        total_amount=total,
        status=DEFAULT_STATUS,
        created_at=datetime.now(timezone.utc),
        items=snapshots,
    )
