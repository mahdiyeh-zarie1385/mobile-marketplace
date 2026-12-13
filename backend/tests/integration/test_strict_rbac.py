"""Red tests for strict RBAC and Super Admin setup (F-031)."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from app.modules.admin.application.seed_super_admin import seed_super_admin
from app.modules.identity.application.register_user import RegisterUser
from app.modules.identity.domain.user import User
from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import Money
from tests.fakes import (
    FakeAuditLogRepository,
    FakePasswordHasher,
    FakeProductRepository,
    FakeUserRepository,
    make_user,
)

SUPER_EMAIL = "zariemahdiyeh@gmail.com"
SUPER_PASSWORD = "mahdiyeh.zarie1385"


def test_registration_defaults_to_buyer_only() -> None:
    repo = FakeUserRepository()

    user = RegisterUser(repo, FakePasswordHasher()).execute(
        "buyer@example.com", "valid-password"
    )

    assert user.roles == ("buyer",)
    assert "seller" not in user.roles
    assert "admin" not in user.roles


def test_seed_super_admin_creates_admin_account() -> None:
    repo = FakeUserRepository()

    user = seed_super_admin(repo, FakePasswordHasher(), SUPER_EMAIL, SUPER_PASSWORD)

    assert str(user.email) == SUPER_EMAIL
    assert user.roles == ("buyer", "admin")
    assert repo.get_by_email(SUPER_EMAIL) is not None


def test_seed_super_admin_is_idempotent() -> None:
    repo = FakeUserRepository()

    first = seed_super_admin(repo, FakePasswordHasher(), SUPER_EMAIL, SUPER_PASSWORD)
    second = seed_super_admin(repo, FakePasswordHasher(), SUPER_EMAIL, SUPER_PASSWORD)

    assert first.id == second.id
    assert second.roles.count("admin") == 1
    assert repo.count_all() == 1


def admin_product() -> Product:
    return Product.create(
        seller_profile_id=uuid4(),
        title="قاب نامناسب",
        description="",
        money=Money.from_decimal_string("19.99", "EUR"),
        stock=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["StockQuantity"]
        ).StockQuantity(5),
        category=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["Category"]
        ).Category("cases"),
        images=__import__(
            "app.modules.catalog.domain.value_objects", fromlist=["ImageUrls"]
        ).ImageUrls([]),
    )


def build_admin_client(current_user=None):
    app = create_app()
    products = FakeProductRepository()
    product = admin_product()
    products.add(product)
    audit = FakeAuditLogRepository()
    app.dependency_overrides[deps.get_product_repository] = lambda: products
    app.dependency_overrides[deps.get_audit_log_repository] = lambda: audit
    if current_user is not None:
        app.dependency_overrides[deps.get_current_user] = lambda: current_user
    return TestClient(app), product.id, products, audit


def test_admin_can_remove_product_marketplace_wide() -> None:
    admin = make_user(email=SUPER_EMAIL, roles=("buyer", "admin"))
    client, product_id, products, audit = build_admin_client(admin)

    response = client.delete(f"/api/v1/admin/products/{product_id}")

    assert response.status_code == 204
    assert products.get_by_id(product_id).status == "archived"  # type: ignore[union-attr]
    assert audit.entries[0].action == "product_removed"  # type: ignore[attr-defined]


def test_buyer_cannot_remove_product() -> None:
    buyer = make_user(email="buyer@example.com", roles=("buyer",))
    client, product_id, products, _ = build_admin_client(buyer)

    response = client.delete(f"/api/v1/admin/products/{product_id}")

    assert response.status_code == 403
    assert products.get_by_id(product_id).status == "active"  # type: ignore[union-attr]
