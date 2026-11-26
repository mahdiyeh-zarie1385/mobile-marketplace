"""Red tests for the product HTTP API."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.catalog.domain.errors import ProductForbiddenError
from app.modules.identity.domain.errors import InvalidTokenError
from tests.fakes import FakeProductRepository


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    repo = FakeProductRepository()
    seller_id = uuid4()
    app.dependency_overrides[deps.get_product_repository] = lambda: repo
    app.dependency_overrides[deps.get_current_seller_profile] = lambda: {
        "id": seller_id,
        "user_id": uuid4(),
        "shop_name": "Alice Cases",
    }
    return TestClient(app)


def payload(**overrides: object) -> dict[str, object]:
    body: dict[str, object] = {
        "title": "Phone Case",
        "description": "A sturdy case.",
        "price": "19.99",
        "currency": "EUR",
        "stock_quantity": 10,
        "category": "cases",
        "images": ["https://cdn.example.com/case.jpg"],
    }
    body.update(overrides)
    return body


def create(client: TestClient, **overrides: object):
    return client.post("/api/v1/products", json=payload(**overrides))


def test_create_returns_201_with_minor_unit_price(client: TestClient) -> None:
    response = create(client)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Phone Case"
    assert body["price"] == "19.99"
    assert body["currency"] == "EUR"
    assert body["price_minor_units"] == 1999
    assert body["status"] == "active"


def test_anonymous_create_returns_401(client: TestClient) -> None:
    assert client.app is not None

    def anonymous() -> None:
        raise InvalidTokenError("A bearer access token is required.")

    client.app.dependency_overrides[deps.get_current_seller_profile] = anonymous

    response = create(client)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def test_buyer_create_returns_403(client: TestClient) -> None:
    assert client.app is not None

    def buyer() -> None:
        raise ProductForbiddenError("A seller profile is required.")

    client.app.dependency_overrides[deps.get_current_seller_profile] = buyer

    response = create(client)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "PRODUCT_FORBIDDEN"


def test_list_own_products_returns_only_own_active_items(client: TestClient) -> None:
    create(client, title="First")
    create(client, title="Second")

    response = client.get("/api/v1/sellers/me/products?page=1&page_size=10")

    assert response.status_code == 200
    body = response.json()
    assert [item["title"] for item in body["items"]] == ["First", "Second"]
    assert body["total"] == 2


def test_get_product_by_id_returns_200(client: TestClient) -> None:
    created = create(client).json()

    response = client.get(f"/api/v1/products/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Phone Case"


def test_get_unknown_product_returns_404(client: TestClient) -> None:
    response = client.get(f"/api/v1/products/{uuid4()}")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


def test_update_returns_200_and_rejects_invalid_price(client: TestClient) -> None:
    created = create(client).json()

    updated = client.put(
        f"/api/v1/products/{created['id']}",
        json=payload(title="Updated", price="24.50"),
    )
    invalid = client.put(
        f"/api/v1/products/{created['id']}",
        json=payload(price="10.999"),
    )

    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"
    assert updated.json()["price_minor_units"] == 2450
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"


def test_another_sellers_product_returns_403(client: TestClient) -> None:
    created = create(client).json()
    assert client.app is not None
    other_seller_id = uuid4()
    client.app.dependency_overrides[deps.get_current_seller_profile] = lambda: {
        "id": other_seller_id,
        "user_id": uuid4(),
        "shop_name": "Other Shop",
    }

    response = client.put(
        f"/api/v1/products/{created['id']}", json=payload(title="Stolen")
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "PRODUCT_FORBIDDEN"


def test_delete_archives_product_and_hides_it(client: TestClient) -> None:
    created = create(client).json()

    deleted = client.delete(f"/api/v1/products/{created['id']}")
    after = client.get(f"/api/v1/products/{created['id']}")
    listed = client.get("/api/v1/sellers/me/products?page=1&page_size=10")

    assert deleted.status_code == 204
    assert after.status_code == 404
    assert listed.json()["items"] == []


def test_negative_stock_returns_422(client: TestClient) -> None:
    response = create(client, stock_quantity=-1)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
