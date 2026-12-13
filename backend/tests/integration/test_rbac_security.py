"""RBAC enforcement regression tests (F-030 Step 1)."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.catalog.domain.errors import ProductForbiddenError
from app.modules.identity.domain.errors import InvalidTokenError
from tests.fakes import FakeProductRepository, FakeUserRepository, claims, make_user

BUYER = make_user(email="buyer@example.com", roles=("buyer",))
SELLER_A = make_user(email="a@example.com", roles=("seller",))
SELLER_B = make_user(email="b@example.com", roles=("seller",))
ADMIN = make_user(email="admin@example.com", roles=("buyer", "admin"))


def build_client(current_user=None, seller_profile_id=None, token_claims=None):
    app = create_app()
    users = FakeUserRepository([BUYER, SELLER_A, SELLER_B, ADMIN])
    products = FakeProductRepository()
    products.add_product_for_seller(SELLER_A.id, "قاب", "توضیح", 1999, "EUR", "cases")
    product_id = str(next(iter(products._products.values())).id)

    app.dependency_overrides[deps.get_user_repository] = lambda: users
    app.dependency_overrides[deps.get_product_repository] = lambda: products

    if token_claims is not None:
        class FakeTokens:
            def decode_access_token(self, token: str) -> dict[str, object]:
                return token_claims

            def issue_access_token(self, user: object) -> str:
                return "token"

        app.dependency_overrides[deps.get_token_service] = lambda: FakeTokens()
    elif current_user is not None:
        app.dependency_overrides[deps.get_current_user] = lambda: current_user
    elif current_user is None and seller_profile_id is None:
        def anonymous() -> None:
            raise InvalidTokenError("A bearer access token is required.")

        app.dependency_overrides[deps.get_current_user] = anonymous

    if seller_profile_id is not None:
        app.dependency_overrides[deps.get_current_seller_profile] = lambda: {
            "id": str(seller_profile_id),
            "user_id": str(uuid4()),
            "shop_name": "فروشگاه تست",
        }

    return TestClient(app), product_id


def test_anonymous_admin_request_is_401() -> None:
    client, _ = build_client()

    response = client.get("/api/v1/admin/users")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


@pytest.mark.parametrize("user", [BUYER, SELLER_A])
def test_non_admin_admin_request_is_403(user) -> None:
    client, _ = build_client(current_user=user)

    response = client.get("/api/v1/admin/users")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ADMIN_FORBIDDEN"


def test_admin_list_has_no_password_hash() -> None:
    client, _ = build_client(current_user=ADMIN)

    response = client.get("/api/v1/admin/users")

    assert response.status_code == 200
    assert all("password_hash" not in item for item in response.json()["items"])


def test_admin_role_comes_from_db_not_stale_jwt_claim() -> None:
    stale_claims = claims(sub=str(ADMIN.id), roles=["buyer"])
    client, _ = build_client(token_claims=stale_claims)

    response = client.get("/api/v1/admin/users", headers={"Authorization": "Bearer token"})

    assert response.status_code == 200


def test_buyer_cannot_create_product() -> None:
    app = create_app()

    def buyer_profile():
        raise ProductForbiddenError("A seller profile is required.")

    app.dependency_overrides[deps.get_current_seller_profile] = buyer_profile

    response = TestClient(app).post(
        "/api/v1/products",
        json={
            "title": "قاب",
            "description": "توضیح",
            "price": "19.99",
            "currency": "EUR",
            "stock_quantity": 1,
            "category": "cases",
            "images": [],
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "PRODUCT_FORBIDDEN"


def test_seller_cannot_mutate_or_read_another_sellers_product() -> None:
    client, product_id = build_client(seller_profile_id=SELLER_B.id)
    payload = {
        "title": "دزدیده شده",
        "description": "توضیح",
        "price": "19.99",
        "currency": "EUR",
        "stock_quantity": 1,
        "category": "cases",
        "images": [],
    }

    assert client.put(f"/api/v1/products/{product_id}", json=payload).status_code == 403
    assert client.delete(f"/api/v1/products/{product_id}").status_code == 403
    assert client.get(f"/api/v1/products/{product_id}").status_code == 403
