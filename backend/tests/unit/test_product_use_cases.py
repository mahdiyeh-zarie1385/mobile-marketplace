"""Red tests for product CRUD use cases."""

from uuid import uuid4

import pytest

from app.modules.catalog.application.archive_product import ArchiveProduct
from app.modules.catalog.application.create_product import CreateProduct
from app.modules.catalog.application.list_products import ListProducts
from app.modules.catalog.application.update_product import UpdateProduct
from app.modules.catalog.domain.errors import (
    ProductForbiddenError,
    ProductNotFoundError,
)
from tests.fakes import FakeProductRepository


def create(repo: FakeProductRepository, seller_id: object, title: str = "Phone Case"):
    return CreateProduct(repo).execute(
        seller_profile_id=seller_id,
        title=title,
        description="A sturdy case.",
        price="19.99",
        currency="EUR",
        stock_quantity=10,
        category="cases",
        images=["https://cdn.example.com/case.jpg"],
    )


def test_create_builds_product_with_minor_unit_price() -> None:
    repo = FakeProductRepository()
    seller_id = uuid4()

    product = create(repo, seller_id)

    assert product.title == "Phone Case"
    assert product.price_minor_units == 1999
    assert product.currency == "EUR"
    assert product.stock_quantity == 10
    assert product.status == "active"
    assert product.seller_profile_id == seller_id


def test_update_preserves_owner_and_created_timestamp() -> None:
    repo = FakeProductRepository()
    seller_id = uuid4()
    original = create(repo, seller_id)
    created_at = original.created_at

    updated = UpdateProduct(repo).execute(
        seller_profile_id=seller_id,
        product_id=original.id,
        title="Updated Case",
        description="Better case.",
        price="24.50",
        currency="EUR",
        stock_quantity=5,
        category="cases",
        images=[],
    )

    assert updated.title == "Updated Case"
    assert updated.price_minor_units == 2450
    assert updated.seller_profile_id == seller_id
    assert updated.created_at == created_at
    assert updated.id == original.id


def test_update_by_another_seller_is_forbidden() -> None:
    repo = FakeProductRepository()
    product = create(repo, uuid4())

    with pytest.raises(ProductForbiddenError):
        UpdateProduct(repo).execute(
            seller_profile_id=uuid4(),
            product_id=product.id,
            title="Stolen",
            description="",
            price="1.00",
            currency="EUR",
            stock_quantity=1,
            category="cases",
            images=[],
        )


def test_archive_is_soft_and_hides_product() -> None:
    repo = FakeProductRepository()
    seller_id = uuid4()
    product = create(repo, seller_id)

    archived = ArchiveProduct(repo).execute(seller_id, product.id)

    assert archived.status == "archived"
    assert repo.get_by_id(product.id) is archived
    assert repo.get_by_id_for_seller(product.id, seller_id) is None


def test_archive_by_another_seller_is_forbidden() -> None:
    repo = FakeProductRepository()
    product = create(repo, uuid4())

    with pytest.raises(ProductForbiddenError):
        ArchiveProduct(repo).execute(uuid4(), product.id)


def test_unknown_product_raises_not_found() -> None:
    repo = FakeProductRepository()

    with pytest.raises(ProductNotFoundError):
        ArchiveProduct(repo).execute(uuid4(), uuid4())


def test_list_only_returns_active_own_products_with_pagination() -> None:
    repo = FakeProductRepository()
    seller_id = uuid4()
    other_seller = uuid4()
    create(repo, seller_id, "First")
    create(repo, seller_id, "Second")
    create(repo, other_seller, "Other")
    archived = create(repo, seller_id, "Archived")
    ArchiveProduct(repo).execute(seller_id, archived.id)

    first_page = ListProducts(repo).execute(seller_id, page=1, page_size=1)
    all_own = ListProducts(repo).execute(seller_id, page=1, page_size=10)

    assert [p.title for p in first_page] == ["First"]
    assert [p.title for p in all_own] == ["First", "Second"]
