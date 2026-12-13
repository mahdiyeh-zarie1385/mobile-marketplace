"""Port for coupon persistence."""

from typing import Protocol, runtime_checkable

from app.modules.coupons.domain.coupon import Coupon


@runtime_checkable
class CouponRepository(Protocol):
    def add(self, coupon: Coupon) -> Coupon: ...

    def get_by_code(self, code: str) -> Coupon | None: ...

    def get_by_id(self, coupon_id: object) -> Coupon | None: ...

    def list_all(self, limit: int, offset: int) -> list[Coupon]: ...

    def count_all(self) -> int: ...

    def save(self, coupon: Coupon) -> Coupon: ...
