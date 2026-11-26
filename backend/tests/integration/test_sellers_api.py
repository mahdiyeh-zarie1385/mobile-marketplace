"""Red tests for the seller profile HTTP API (written before implementation)."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.identity.domain.errors import InvalidTokenError
from tests.fakes import FakeSellerProfileStore, make_user


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    store = FakeSellerProfileStore()
    current_user = make_user()
    app.dependency_overrides[deps.get_seller_profile_store] = lambda: store
    app.dependency_overrides[deps.get_current_user] = lambda: current_user
    return TestClient(app)


def payload(**overrides: object) -> dict[str, object]:
    body: dict[str, object] = {
        "name": "Alice",
        "shop_name": "Alice Cases",
        "bio": "Cases for every phone.",
        "contact_info": {"email": "alice@example.com"},
    }
    body.update(overrides)
    return body


def create(client: TestClient, **overrides: object):
    return client.post("/api/v1/sellers/me", json=payload(**overrides))


def test_create_returns_201_with_profile(client: TestClient) -> None:
    response = create(client)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Alice"
    assert body["shop_name"] == "Alice Cases"
    assert body["slug"] == "alice-cases"
    assert body["contact_info"] == {"email": "alice@example.com"}
    assert body["status"] == "published"


def test_duplicate_create_returns_409(client: TestClient) -> None:
    create(client)
    response = create(client, shop_name="Another Shop")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SELLER_PROFILE_ALREADY_EXISTS"


def test_anonymous_create_returns_401(client: TestClient) -> None:
    assert client.app is not None

    def anonymous() -> None:
        raise InvalidTokenError("A bearer access token is required.")

    client.app.dependency_overrides[deps.get_current_user] = anonymous

    response = create(client)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def test_get_own_profile_returns_404_when_missing(client: TestClient) -> None:
    response = client.get("/api/v1/sellers/me")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SELLER_PROFILE_NOT_FOUND"


def test_get_own_profile_returns_created_profile(client: TestClient) -> None:
    create(client)

    response = client.get("/api/v1/sellers/me")

    assert response.status_code == 200
    assert response.json()["shop_name"] == "Alice Cases"


def test_update_own_profile_preserves_slug(client: TestClient) -> None:
    create(client)

    response = client.put(
        "/api/v1/sellers/me",
        json=payload(
            name="Alice Updated",
            shop_name="Alice New Shop",
            bio="Updated bio",
            contact_info={"phone": "+353870000000"},
        ),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "alice-cases"
    assert body["shop_name"] == "Alice New Shop"
    assert body["contact_info"]["phone"] == "+353870000000"


def test_another_user_cannot_update_a_profile(client: TestClient) -> None:
    create(client)
    assert client.app is not None
    client.app.dependency_overrides[deps.get_current_user] = lambda: make_user(id=uuid4())

    response = client.put("/api/v1/sellers/me", json=payload(name="Mallory"))

    # /me scoping means the other user has no addressable profile; do not leak existence.
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SELLER_PROFILE_NOT_FOUND"


def test_public_profile_by_slug_hides_private_fields(client: TestClient) -> None:
    create(client)

    response = client.get("/api/v1/sellers/alice-cases")

    assert response.status_code == 200
    body = response.json()
    assert body["shop_name"] == "Alice Cases"
    assert body["bio"] == "Cases for every phone."
    assert "user_id" not in body
    assert "status" not in body
    assert "password_hash" not in body


def test_unknown_slug_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/sellers/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SELLER_PROFILE_NOT_FOUND"


def test_invalid_contact_info_returns_422(client: TestClient) -> None:
    response = create(client, contact_info={})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
