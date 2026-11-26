"""Red tests for seller profile validation and slug generation."""

import pytest

from app.modules.sellers.domain.errors import SellerValidationError
from app.modules.sellers.domain.value_objects import (
    Bio,
    ContactInfo,
    SellerName,
    ShopName,
    generate_slug,
)


def test_seller_name_strips_whitespace_and_enforces_length() -> None:
    assert str(SellerName("  Alice  ")) == "Alice"

    with pytest.raises(SellerValidationError):
        SellerName("A")
    with pytest.raises(SellerValidationError):
        SellerName("x" * 101)


def test_shop_name_enforces_length() -> None:
    assert str(ShopName("Alice Phone Cases")) == "Alice Phone Cases"

    with pytest.raises(SellerValidationError):
        ShopName("")
    with pytest.raises(SellerValidationError):
        ShopName("x" * 101)


def test_bio_allows_empty_but_rejects_overlong_text() -> None:
    assert str(Bio("")) == ""
    assert str(Bio("Short bio")) == "Short bio"

    with pytest.raises(SellerValidationError):
        Bio("x" * 1001)


def test_contact_info_requires_at_least_one_field() -> None:
    info = ContactInfo(email="seller@example.com", website="https://shop.example.com")

    assert info.as_dict() == {
        "email": "seller@example.com",
        "phone": None,
        "website": "https://shop.example.com",
    }

    with pytest.raises(SellerValidationError):
        ContactInfo()
    with pytest.raises(SellerValidationError):
        ContactInfo(email="   ")


def test_contact_info_rejects_unknown_keys_and_long_values() -> None:
    with pytest.raises(SellerValidationError):
        ContactInfo(phone="x" * 201)
    with pytest.raises(SellerValidationError):
        ContactInfo(unknown="value")  # type: ignore[call-arg]


def test_generate_slug_normalizes_shop_name() -> None:
    assert generate_slug("Alice's Phone Cases!") == "alices-phone-cases"
    assert generate_slug("  Case & Cable  ").startswith("case-cable")

    with pytest.raises(SellerValidationError):
        generate_slug("!!!")
