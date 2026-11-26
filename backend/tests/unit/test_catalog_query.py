"""Red tests for public catalog query validation."""

import pytest

from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.errors import ProductValidationError


def test_default_query_is_valid() -> None:
    query = CatalogQuery.from_params()

    assert query.term is None
    assert query.category is None
    assert query.page == 1
    assert query.page_size == 20
    assert query.min_price_minor_units is None
    assert query.max_price_minor_units is None


def test_search_term_is_trimmed_and_wildcards_are_escaped() -> None:
    query = CatalogQuery.from_params(q="  50%_case ")

    assert query.term == r"50\%\_case"
    assert query.category is None


def test_blank_search_term_is_treated_as_no_search() -> None:
    query = CatalogQuery.from_params(q="   ")

    assert query.term is None


def test_category_is_normalized() -> None:
    assert CatalogQuery.from_params(category="  Cases ").category == "cases"


def test_price_bounds_require_currency_and_use_minor_units() -> None:
    query = CatalogQuery.from_params(
        min_price="10.00", max_price="20.50", currency=" eur "
    )

    assert query.min_price_minor_units == 1000
    assert query.max_price_minor_units == 2050
    assert query.currency == "EUR"


def test_price_bounds_without_currency_are_rejected() -> None:
    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(min_price="10.00")

    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(max_price="20.00")


def test_invalid_price_range_is_rejected() -> None:
    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(
            min_price="20.00", max_price="10.00", currency="EUR"
        )

    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(min_price="10.999", currency="EUR")


def test_currency_filter_without_price_bounds_is_allowed() -> None:
    query = CatalogQuery.from_params(currency="usd")

    assert query.currency == "USD"
    assert query.min_price_minor_units is None


def test_pagination_bounds_are_enforced() -> None:
    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(page=0)
    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(page_size=0)
    with pytest.raises(ProductValidationError):
        CatalogQuery.from_params(page_size=101)
