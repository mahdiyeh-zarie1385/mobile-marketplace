"""Public catalog query object with validation and ADR-0004 money handling."""

import re
from dataclasses import dataclass

from app.modules.catalog.domain.errors import ProductValidationError
from app.modules.catalog.domain.value_objects import Money

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
MIN_CATEGORY_LENGTH = 2


@dataclass(frozen=True)
class CatalogQuery:
    term: str | None
    category: str | None
    min_price_minor_units: int | None
    max_price_minor_units: int | None
    currency: str | None
    min_discount_percent: int | None
    page: int
    page_size: int

    @classmethod
    def from_params(
        cls,
        q: str | None = None,
        category: str | None = None,
        min_price: str | None = None,
        max_price: str | None = None,
        currency: str | None = None,
        min_discount_percent: int | None = None,
        page: int = 1,
        page_size: int = DEFAULT_PAGE_SIZE,
    ) -> "CatalogQuery":
        term = q.strip() if q and q.strip() else None
        if term:
            # Literal substring search: user-supplied wildcards are escaped.
            term = term.replace("%", r"\%").replace("_", r"\_")

        normalized_category = category.strip().lower() if category and category.strip() else None
        if normalized_category and len(normalized_category) < MIN_CATEGORY_LENGTH:
            raise ProductValidationError("Category filter is too short.")

        normalized_currency = currency.strip().upper() if currency and currency.strip() else None
        if normalized_currency and not re.fullmatch(r"[A-Z]{3}", normalized_currency):
            raise ProductValidationError("Currency must be a 3-letter ISO code.")

        minimum: int | None = None
        maximum: int | None = None
        if min_price is not None or max_price is not None:
            if not normalized_currency:
                raise ProductValidationError("Currency is required with a price filter.")
            if min_price is not None:
                minimum = Money.from_decimal_string(min_price, normalized_currency).amount_minor_units
            if max_price is not None:
                maximum = Money.from_decimal_string(max_price, normalized_currency).amount_minor_units
            if minimum is not None and maximum is not None and minimum > maximum:
                raise ProductValidationError("Minimum price cannot exceed maximum price.")

        if min_discount_percent is not None and not 0 <= min_discount_percent <= 100:
            raise ProductValidationError("Discount filter must be between 0 and 100.")

        if page < 1:
            raise ProductValidationError("Page must be at least 1.")
        if page_size < 1 or page_size > MAX_PAGE_SIZE:
            raise ProductValidationError(f"Page size must be between 1 and {MAX_PAGE_SIZE}.")

        return cls(
            term=term,
            category=normalized_category,
            min_price_minor_units=minimum,
            max_price_minor_units=maximum,
            currency=normalized_currency,
            min_discount_percent=min_discount_percent,
            page=page,
            page_size=page_size,
        )
