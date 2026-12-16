"""Coupon aggregate for marketplace-wide cart discounts."""

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from uuid import uuid4

from app.modules.coupons.domain.errors import CouponValidationError


@dataclass(slots=True)
class Coupon:
    id: object
    code: str
    discount_percentage: int
    is_active: bool
    expiry_date: date
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def api_view(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "code": self.code,
            "discount_percentage": self.discount_percentage,
            "is_active": self.is_active,
            "expiry_date": self.expiry_date.isoformat(),
            "created_at": self.created_at.isoformat(),
        }

    def is_usable(self, today: date | None = None) -> bool:
        return self.is_active and self.expiry_date >= (today or date.today())

    def deactivate(self) -> "Coupon":
        return Coupon(
            id=self.id,
            code=self.code,
            discount_percentage=self.discount_percentage,
            is_active=False,
            expiry_date=self.expiry_date,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )


def normalize_code(raw: str) -> str:
    code = raw.strip().upper()
    if not re.fullmatch(r"[A-Z0-9-]{3,32}", code):
        raise CouponValidationError(
            "Coupon code must be 3-32 uppercase letters, digits or dashes."
        )
    return code


# Expiry dates arrive from <input type="date"> as ISO, but admins also paste
# slash-formatted dates. Accept both and normalize to a single ISO representation.
_EXPIRY_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y")
_EXPIRY_HINT = "Expiry date must be YYYY-MM-DD, YYYY/MM/DD or MM/DD/YYYY."


def parse_expiry(raw: str) -> date:
    """Parse a coupon expiry date, raising a stable validation error otherwise."""
    value = raw.strip()
    for fmt in _EXPIRY_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise CouponValidationError(_EXPIRY_HINT)


def create_coupon(raw_code: str, discount_percentage: int, expiry: str) -> Coupon:
    code = normalize_code(raw_code)
    if not 1 <= discount_percentage <= 100:
        raise CouponValidationError("Discount percentage must be between 1 and 100.")
    expiry_date = parse_expiry(expiry)
    if expiry_date < date.today():
        raise CouponValidationError("Expiry date must be today or in the future.")
    return Coupon(
        id=uuid4(),
        code=code,
        discount_percentage=discount_percentage,
        is_active=True,
        expiry_date=expiry_date,
    )
