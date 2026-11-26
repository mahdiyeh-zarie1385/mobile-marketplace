"""Red tests for the public catalog HTTP API."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from tests.fakes import FakeProductRepository


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    repo = FakeProductRepository()
    seller_id = uuid4()
    repo.seller_shop_names[str(seller_id)] = "Alice Cases"
    repo.published_seller_ids.add(str(seller_id))
    repo.add_product_for_seller(
        seller_id, "Slim Phone Case", "A slim protective case", 1999, "EUR", "cases"
    )
    repo.add_product_for_seller(
        seller_id, "Fast Charger", "USB-C charging cable", 2500, "EUR", "chargers"
    )
    app.dependency_overrides[deps.get_product_repository] = lambda: repo
    return TestClient(app)


def test_public_list_returns_items_without_private_fields(client: TestClient) -> None:
    response = client.get("/api/v1/catalog/products")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2
    first = body["items"][0]
    assert first["title"]
    assert first["shop_name"] == "Alice Cases"
    assert "seller_profile_id" not in first
    assert "status" not in first
    assert "contact_info" not in first


def test_search_query_is_applied(client: TestClient) -> None:
    response = client.get("/api/v1/catalog/products", params={"q": "CHARGER"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()["items"]] == ["Fast Charger"]


def test_category_and_price_filters_are_applied(client: TestClient) -> None:
    response = client.get(
        "/api/v1/catalog/products",
        params={"category": "cases", "min_price": "10.00", "currency": "EUR"},
    )

    assert response.status_code == 200
    assert [item["title"] for item in response.json()["items"]] == ["Slim Phone Case"]


def test_price_filter_without_currency_returns_422(client: TestClient) -> None:
    response = client.get(
        "/api/v1/catalog/products", params={"min_price": "10.00"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_invalid_pagination_returns_422(client: TestClient) -> None:
    response = client.get(
        "/api/v1/catalog/products", params={"page": 0, "page_size": 101}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_pagination_returns_requested_page(client: TestClient) -> None:
    response = client.get(
        "/api/v1/catalog/products", params={"page": 2, "page_size": 1}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 2
    assert body["page_size"] == 1
    assert body["total"] == 2
    assert len(body["items"]) == 1


def test_public_detail_returns_product_or_404(client: TestClient) -> None:
    listed = client.get("/api/v1/catalog/products").json()["items"]
    found = client.get(f"/api/v1/catalog/products/{listed[0]['id']}")
    missing = client.get(f"/api/v1/catalog/products/{uuid4()}")

    assert found.status_code == 200
    assert found.json()["shop_name"] == "Alice Cases"
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "PRODUCT_NOT_FOUND"
