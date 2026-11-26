"""Red tests for product validation and money conversion."""

import pytest

from app.modules.catalog.domain.errors import ProductValidationError
from app.modules.catalog.domain.value_objects import (
    Category,
    Description,
    ImageUrls,
    Money,
    StockQuantity,
    Title,
)


def test_price_string_is_converted_to_integer_minor_units() -> None:
    money = Money.from_decimal_string("19.99", "EUR")

    assert money.amount_minor_units == 1999
    assert money.currency == "EUR"
    assert money.display() == "19.99"


def test_currency_is_normalized_and_validated() -> None:
    assert Money.from_decimal_string("5", "eur").currency == "EUR"

    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("5", "EU")
    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("5", "US1")


def test_price_rejects_bad_values_and_excess_precision() -> None:
    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("0", "EUR")
    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("-1.00", "EUR")
    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("10.999", "EUR")
    with pytest.raises(ProductValidationError):
        Money.from_decimal_string("not-a-price", "EUR")


def test_zero_decimal_currency_uses_no_minor_units() -> None:
    money = Money.from_decimal_string("1000", "JPY")

    assert money.amount_minor_units == 1000
    assert money.display() == "1000"


def test_stock_quantity_rejects_negative_and_fractional_values() -> None:
    assert StockQuantity(0).value == 0
    assert StockQuantity(12).value == 12

    with pytest.raises(ProductValidationError):
        StockQuantity(-1)
    with pytest.raises(ProductValidationError):
        StockQuantity(1.5)  # type: ignore[arg-type]


@pytest.mark.parametrize("value", ["", "x", " "])
def test_title_and_category_have_minimum_length(value: str) -> None:
    with pytest.raises(ProductValidationError):
        Title(value)
    with pytest.raises(ProductValidationError):
        Category(value)


def test_description_may_be_empty_but_not_too_long() -> None:
    assert str(Description("")) == ""

    with pytest.raises(ProductValidationError):
        Description("x" * 5001)


def test_images_are_validated_urls_with_a_count_limit() -> None:
    urls = ImageUrls(["https://cdn.example.com/a.jpg", "http://cdn.example.com/b.png"])

    assert urls.values == (
        "https://cdn.example.com/a.jpg",
        "http://cdn.example.com/b.png",
    )

    with pytest.raises(ProductValidationError):
        ImageUrls(["ftp://cdn.example.com/a.jpg"])
    with pytest.raises(ProductValidationError):
        ImageUrls(["https://cdn.example.com/a.jpg"] * 9)
    with pytest.raises(ProductValidationError):
        ImageUrls(["not-a-url"])
