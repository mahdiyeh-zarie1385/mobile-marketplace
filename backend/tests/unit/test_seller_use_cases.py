"""Red tests for seller profile use cases."""

from uuid import uuid4

import pytest

from app.modules.sellers.application.create_seller_profile import CreateSellerProfile
from app.modules.sellers.application.get_seller_profile import GetSellerProfile
from app.modules.sellers.application.update_seller_profile import UpdateSellerProfile
from app.modules.sellers.domain.errors import (
    SellerProfileAlreadyExistsError,
    SellerProfileNotFoundError,
)
from tests.fakes import FakeSellerProfileStore


def create_profile(store: FakeSellerProfileStore, user_id: object, shop_name: str = "Alice Cases"):
    return CreateSellerProfile(store).execute(
        user_id=user_id,
        name="Alice",
        shop_name=shop_name,
        bio="Cases for every phone.",
        contact_info={"email": "alice@example.com"},
    )


def test_create_builds_profile_slug_and_grants_seller_role() -> None:
    store = FakeSellerProfileStore()
    user_id = uuid4()

    profile = create_profile(store, user_id)

    assert profile.name == "Alice"
    assert profile.shop_name == "Alice Cases"
    assert profile.slug == "alice-cases"
    assert profile.contact_info == {"email": "alice@example.com"}
    assert store.granted_seller_roles == [str(user_id)]
    assert store.get_by_slug("alice-cases") is profile


def test_create_rejects_second_profile_for_same_user() -> None:
    store = FakeSellerProfileStore()
    user_id = uuid4()
    create_profile(store, user_id)

    with pytest.raises(SellerProfileAlreadyExistsError):
        create_profile(store, user_id)


def test_slug_collision_gets_deterministic_suffix() -> None:
    store = FakeSellerProfileStore()
    create_profile(store, uuid4(), shop_name="Alice Cases")

    second = create_profile(store, uuid4(), shop_name="Alice Cases")

    assert second.slug == "alice-cases-2"
    assert store.slug_exists("alice-cases")


def test_update_preserves_slug_and_owner() -> None:
    store = FakeSellerProfileStore()
    user_id = uuid4()
    profile = create_profile(store, user_id)

    updated = UpdateSellerProfile(store).execute(
        user_id=user_id,
        name="Alice Updated",
        shop_name="Alice New Shop",
        bio="New bio",
        contact_info={"phone": "+353870000000"},
    )

    assert updated.slug == "alice-cases"
    assert updated.user_id == user_id
    assert updated.shop_name == "Alice New Shop"
    assert store.get_by_user_id(user_id) is updated


def test_update_for_user_without_profile_is_not_found() -> None:
    store = FakeSellerProfileStore()
    create_profile(store, uuid4())

    # /me-scoped lookups never reveal whether another seller owns a profile.
    with pytest.raises(SellerProfileNotFoundError):
        UpdateSellerProfile(store).execute(
            user_id=uuid4(),
            name="Mallory",
            shop_name="Mallory Shop",
            bio="",
            contact_info={"phone": "123"},
        )


def test_get_by_slug_returns_public_view_without_private_fields() -> None:
    store = FakeSellerProfileStore()
    create_profile(store, uuid4())

    public = GetSellerProfile(store).by_slug("alice-cases")

    assert public["shop_name"] == "Alice Cases"
    assert public["slug"] == "alice-cases"
    assert "user_id" not in public
    assert "password_hash" not in public
    assert "status" not in public


def test_get_by_slug_for_unknown_profile_raises_not_found() -> None:
    store = FakeSellerProfileStore()

    with pytest.raises(SellerProfileNotFoundError):
        GetSellerProfile(store).by_slug("missing-shop")


def test_get_by_user_id_for_missing_profile_raises_not_found() -> None:
    store = FakeSellerProfileStore()

    with pytest.raises(SellerProfileNotFoundError):
        GetSellerProfile(store).by_user_id(uuid4())
