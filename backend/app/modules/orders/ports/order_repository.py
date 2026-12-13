"""Port for order persistence with buyer-scoped reads."""

from typing import Protocol, runtime_checkable

from app.modules.orders.domain.order import Order


@runtime_checkable
class OrderRepository(Protocol):
    def add(self, order: Order) -> Order: ...

    def get_by_id(self, order_id: object) -> Order | None: ...

    def list_by_buyer(
        self, buyer_user_id: object, limit: int, offset: int
    ) -> list[Order]: ...

    def count_by_buyer(self, buyer_user_id: object) -> int: ...

    def list_all(self, limit: int, offset: int) -> list[Order]: ...

    def count_all(self) -> int: ...
