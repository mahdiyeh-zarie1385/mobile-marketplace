"""Product validation and exact money conversion (ADR-0004)."""

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from app.modules.catalog.domain.errors import ProductValidationError

def discount_percent(price_minor_units: int, discount_minor_units: int | None) -> int:
    if not discount_minor_units or discount_minor_units <= 0:
        return 0
    if discount_minor_units >= price_minor_units:
        return 0
    return int(round((price_minor_units - discount_minor_units) * 100 / price_minor_units))


def parse_discount(
    raw_price: str, currency: str, base_price: str, base_currency: str
) -> Money:
    """Validate a discount against the product's base price and currency."""
    discount = Money.from_decimal_string(raw_price, currency)
    base = Money.from_decimal_string(base_price, base_currency)
    if discount.currency != base.currency:
        raise ProductValidationError("Discount currency must match the product price.")
    if discount.amount_minor_units >= base.amount_minor_units:
        raise ProductValidationError("Discount must be lower than the product price.")
    return discount


ZERO_DECIMAL_CURRENCIES = frozenset(
    {"JPY", "KRW", "VND", "CLP", "ISK", "BIF", "DJF", "GNF", "KMF", "PYG", "RWF", "UGX", "XAF", "XOF", "XPF"}
)


def _bounded_text(value: str, field: str, minimum: int, maximum: int) -> str:
    if not isinstance(value, str):
        raise ProductValidationError(f"{field} must be text.")
    cleaned = value.strip()
    if len(cleaned) < minimum or len(cleaned) > maximum:
        raise ProductValidationError(
            f"{field} must be between {minimum} and {maximum} characters."
        )
    return cleaned


@dataclass(frozen=True)
class Title:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "value", _bounded_text(self.value, "Title", 2, 200)
        )

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Description:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str) or len(self.value) > 5000:
            raise ProductValidationError("Description must be at most 5000 characters.")
        object.__setattr__(self, "value", self.value)

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Category:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "value", _bounded_text(self.value, "Category", 2, 80)
        )

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class StockQuantity:
    value: int

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not isinstance(self.value, int):
            raise ProductValidationError("Stock quantity must be an integer.")
        if self.value < 0:
            raise ProductValidationError("Stock quantity cannot be negative.")


@dataclass(frozen=True)
class ImageUrls:
    values: tuple[str, ...]

    def __init__(self, values: list[str] | tuple[str, ...]) -> None:
        if not isinstance(values, (list, tuple)):
            raise ProductValidationError("Images must be a list of URLs.")
        if len(values) > 8:
            raise ProductValidationError("A product may have at most 8 images.")
        cleaned: list[str] = []
        for value in values:
            if not isinstance(value, str) or len(value) > 500:
                raise ProductValidationError("Each image URL must be a short string.")
            if not re.match(r"^https?://\S+$", value.strip()):
                raise ProductValidationError("Image URLs must use HTTP or HTTPS.")
            cleaned.append(value.strip())
        object.__setattr__(self, "values", tuple(cleaned))


@dataclass(frozen=True)
class Money:
    amount_minor_units: int
    currency: str

    @classmethod
    def from_decimal_string(cls, raw_price: str, raw_currency: str) -> "Money":
        currency = raw_currency.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", currency):
            raise ProductValidationError("Currency must be a 3-letter ISO code.")
        try:
            value = Decimal(str(raw_price).strip())
        except (InvalidOperation, ValueError) as exc:
            raise ProductValidationError("Price must be a decimal number.") from exc
        if not value.is_finite() or value <= 0:
            raise ProductValidationError("Price must be a positive number.")
        exponent = 0 if currency in ZERO_DECIMAL_CURRENCIES else 2
        quantum = Decimal(1).scaleb(-exponent)
        if value != value.quantize(quantum):
            raise ProductValidationError(
                f"{currency} prices allow at most {exponent} decimal places."
            )
        minor = int(value.quantize(quantum) * (10**exponent))
        return cls(amount_minor_units=minor, currency=currency)

    @classmethod
    def from_minor_units(cls, amount_minor_units: int, currency: str) -> "Money":
        return cls(amount_minor_units=amount_minor_units, currency=currency)

    def display(self) -> str:
        if self.currency in ZERO_DECIMAL_CURRENCIES:
            return str(self.amount_minor_units)
        amount = self.amount_minor_units
        return f"{amount // 100}.{amount % 100:02d}"
