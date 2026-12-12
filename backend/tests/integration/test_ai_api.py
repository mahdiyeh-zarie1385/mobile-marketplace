"""Red tests for AI endpoints and server-side key isolation."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.ai.infrastructure.local_provider import LocalAiProvider
from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import Money
from tests.fakes import FakeProductRepository

RATES = {"EUR": "60000", "USD": "55000", "JPY": "400"}


def catalog_product() -> Product:
    return Product.create(
        seller_profile_id=uuid4(),
        title=" Phone Case ",
        description="",
        money=Money.from_decimal_string("19.99", "EUR"),
        stock=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["StockQuantity"]
        ).StockQuantity(0),
        category=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["Category"]
        ).Category("cases"),
        images=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["ImageUrls"]
        ).ImageUrls([]),
        discount=Money.from_decimal_string("14.99", "EUR"),
    )


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    repo = FakeProductRepository()
    repo.add(catalog_product())
    app.dependency_overrides[deps.get_ai_provider] = lambda: LocalAiProvider(RATES)
    app.dependency_overrides[deps.get_product_repository] = lambda: repo
    return TestClient(app)


def test_chat_uses_catalog_and_toman_prices(client: TestClient) -> None:
    response = client.post("/api/v1/ai/chat", json={"question": "قاب گوشی"})

    assert response.status_code == 200
    body = response.json()
    assert body["ai_mode"] == "local"
    assert "تومان" in body["answer"]
    assert "25" in body["answer"]


def test_chat_rejects_empty_question(client: TestClient) -> None:
    response = client.post("/api/v1/ai/chat", json={"question": "  "})

    assert response.status_code == 422


def test_chat_is_rate_limited(client: TestClient) -> None:
    assert client.app is not None

    class Blocked:
        def check(self, key: str) -> None:
            from app.core.errors import RateLimitExceededError

            raise RateLimitExceededError()

    client.app.dependency_overrides[deps.get_rate_limiter] = lambda: Blocked()

    response = client.post("/api/v1/ai/chat", json={"question": "قاب گوشی"})

    assert response.status_code == 429
    assert response.json()["error"]["code"] == "AUTH_RATE_LIMITED"


def test_description_requires_seller(client: TestClient) -> None:
    assert client.app is not None

    def buyer():
        from app.modules.catalog.domain.errors import ProductForbiddenError

        raise ProductForbiddenError("A seller profile is required.")

    client.app.dependency_overrides[deps.get_current_seller_profile] = buyer

    response = client.post("/api/v1/ai/description", json={"title": "قاب گوشی"})

    assert response.status_code == 403


def test_description_returns_generated_text(client: TestClient) -> None:
    assert client.app is not None
    client.app.dependency_overrides[deps.get_current_seller_profile] = lambda: {
        "id": str(uuid4()),
        "user_id": str(uuid4()),
        "shop_name": "فروشگاه تست",
    }

    response = client.post("/api/v1/ai/description", json={"title": "قاب گوشی"})

    assert response.status_code == 200
    assert response.json()["description"]
