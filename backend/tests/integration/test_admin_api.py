"""Red tests for admin-only endpoints and seller approval."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.identity.domain.errors import InvalidTokenError
from tests.fakes import (
    FakeAuditLogRepository,
    FakeProductRepository,
    FakeSellerProfileStore,
    FakeUserRepository,
    make_user,
)


def pending_seller(store: FakeSellerProfileStore):
    from datetime import datetime, timezone

    from app.modules.sellers.domain.seller_profile import SellerProfile

    profile = SellerProfile(
        id=uuid4(),
        user_id=uuid4(),
        name="Alice",
        shop_name="Alice Cases",
        slug="alice-cases",
        bio="Bio",
        contact_info={"email": "alice@example.com"},
        status="pending",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    store.update(profile)
    return profile


STATE: dict[str, object] = {}


@pytest.fixture()
def client() -> TestClient:
    STATE.clear()
    app = create_app()
    apps: dict[str, object] = {
        "users": FakeUserRepository([make_user(), make_user(email="seller@example.com", roles=("seller",))]),
        "sellers": FakeSellerProfileStore(),
        "products": FakeProductRepository(),
        "audit": FakeAuditLogRepository(),
    }
    profile = pending_seller(apps["sellers"])  # type: ignore[arg-type]
    apps["products"].add_product_for_seller(profile.id, "Case", "A case", 1999, "EUR", "cases")  # type: ignore[attr-defined]
    app.dependency_overrides[deps.get_current_user] = lambda: make_user(
        email="admin@example.com", roles=("buyer", "admin")
    )
    app.dependency_overrides[deps.get_user_repository] = lambda: apps["users"]
    app.dependency_overrides[deps.get_seller_profile_store] = lambda: apps["sellers"]
    app.dependency_overrides[deps.get_product_repository] = lambda: apps["products"]
    app.dependency_overrides[deps.get_audit_log_repository] = lambda: apps["audit"]
    STATE.update(apps)
    return TestClient(app)


def test_admin_can_list_users_without_password_hashes(client: TestClient) -> None:
    response = client.get("/api/v1/admin/users")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2
    assert all("password_hash" not in user for user in body["items"])


def test_admin_can_list_sellers_and_products(client: TestClient) -> None:
    sellers = client.get("/api/v1/admin/sellers")
    products = client.get("/api/v1/admin/products")

    assert sellers.status_code == 200
    assert sellers.json()["items"][0]["status"] == "pending"
    assert products.status_code == 200
    assert products.json()["items"][0]["title"] == "Case"


def test_admin_can_approve_a_pending_seller(client: TestClient) -> None:
    profile = STATE["sellers"]._by_user  # type: ignore[attr-defined]
    seller_id = next(iter(profile.values())).id

    response = client.post(f"/api/v1/admin/sellers/{seller_id}/approve")

    assert response.status_code == 200
    assert response.json()["status"] == "published"
    audit = STATE["audit"]  # type: ignore[attr-defined]
    assert len(audit.entries) == 1
    assert audit.entries[0].action == "seller_approved"  # type: ignore[attr-defined]


def test_admin_can_reject_a_pending_seller_with_reason(client: TestClient) -> None:
    sellers = STATE["sellers"]  # type: ignore[attr-defined]
    seller_id = next(iter(sellers._by_user.values())).id  # type: ignore[attr-defined]

    response = client.post(
        f"/api/v1/admin/sellers/{seller_id}/reject", json={"reason": "Incomplete profile"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    audit = STATE["audit"]  # type: ignore[attr-defined]
    assert audit.entries[0].action == "seller_rejected"  # type: ignore[attr-defined]
    assert audit.entries[0].reason == "Incomplete profile"  # type: ignore[attr-defined]


def test_approve_is_idempotent(client: TestClient) -> None:
    sellers = STATE["sellers"]  # type: ignore[attr-defined]
    seller_id = next(iter(sellers._by_user.values())).id  # type: ignore[attr-defined]

    client.post(f"/api/v1/admin/sellers/{seller_id}/approve")
    client.post(f"/api/v1/admin/sellers/{seller_id}/approve")

    audit = STATE["audit"]  # type: ignore[attr-defined]
    assert len(audit.entries) == 1


def test_reject_requires_a_reason(client: TestClient) -> None:
    sellers = STATE["sellers"]  # type: ignore[attr-defined]
    seller_id = next(iter(sellers._by_user.values())).id  # type: ignore[attr-defined]

    response = client.post(f"/api/v1/admin/sellers/{seller_id}/reject", json={})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_non_admin_is_forbidden(client: TestClient) -> None:
    assert client.app is not None
    client.app.dependency_overrides[deps.get_current_user] = lambda: make_user(
        roles=("seller",)
    )

    response = client.get("/api/v1/admin/users")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ADMIN_FORBIDDEN"


def test_anonymous_is_unauthorized(client: TestClient) -> None:
    assert client.app is not None

    def anonymous() -> None:
        raise InvalidTokenError("A bearer access token is required.")

    client.app.dependency_overrides[deps.get_current_user] = anonymous

    response = client.get("/api/v1/admin/users")

    assert response.status_code == 401


def test_admin_lists_are_paginated(client: TestClient) -> None:
    response = client.get("/api/v1/admin/users", params={"page": 2, "page_size": 1})

    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 2
    assert body["page_size"] == 1
    assert len(body["items"]) == 1
