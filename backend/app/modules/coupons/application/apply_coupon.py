"""Apply a validated coupon to a cart's line items."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from app.modules.coupons.domain.coupon import normalize_code
from app.modules.coupons.domain.errors import (
    CouponInvalidError,
    CouponNotFoundError,
    CouponValidationError,
)
from app.modules.coupons.ports.coupon_repository import CouponRepository


@dataclass(frozen=True)
class DiscountResult:
    original_total: int
    discount_amount: int
    final_total: int
    currency: str
    coupon_code: str


class ApplyCoupon:
    def __init__(self, repository: CouponRepository) -> None:
        self._repository = repository

    def execute(
        self, code: str, items: list[dict[str, object]]
    ) -> DiscountResult:
        normalized = normalize_code(code)
        coupon = self._repository.get_by_code(normalized)
        if coupon is None:
            raise CouponNotFoundError("Coupon code not found.")
        if not coupon.is_usable():
            raise CouponInvalidError("Coupon is inactive or expired.")

        if not items:
            raise CouponValidationError("Cart is empty.")

        currencies = {str(item.get("currency", "IRR")).upper() for item in items}
        if len(currencies) != 1:
            raise CouponValidationError("Mixed currencies are not supported.")
        currency = currencies.pop()

        total = 0
        for item in items:
            quantity = int(item.get("quantity", 0))
            unit_price = int(item.get("unit_price_minor_units", 0))
            if quantity <= 0 or unit_price <= 0:
                raise CouponValidationError("Invalid cart line item.")
            total += quantity * unit_price

        discount = int(
            (Decimal(total) * Decimal(coupon.discount_percentage) / Decimal(100)).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        )
        return DiscountResult(
            original_total=total,
            discount_amount=discount,
            final_total=total - discount,
            currency=currency,
            coupon_code=coupon.code,
        )
