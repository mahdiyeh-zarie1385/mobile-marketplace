"""Red tests for product discount calculation."""

import pytest

from app.modules.catalog.domain.errors import ProductValidationError
from app.modules.catalog.domain.value_objects import (
    Money,
    discount_percent,
    parse_discount,
)


def test_discount_percent_is_rounded_to_whole_number() -> None:
    assert discount_percent(2000, 1500) == 25
    assert discount_percent(1999, None) == 0
    assert discount_percent(1000, 1000) == 0


def test_parse_discount_requires_same_currency_and_lower_price() -> None:
    discount = parse_discount("14.99", "EUR", "19.99", "EUR")

    assert discount.amount_minor_units == 1499
    assert discount.currency == "EUR"

    with pytest.raises(ProductValidationError):
        parse_discount("20.00", "EUR", "19.99", "EUR")

    with pytest.raises(ProductValidationError):
        parse_discount("10.00", "USD", "19.99", "EUR")
