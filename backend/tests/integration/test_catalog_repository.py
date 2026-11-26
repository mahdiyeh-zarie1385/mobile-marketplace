"""Red tests for public catalog repository queries."""

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.infrastructure.database import Base, SellerProfileModel
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.product import Product
from app.modules.catalog.infrastructure.sqlalchemy_product_repository import (
    SqlAlchemyProductRepository,
)
from tests.fakes import make_user


@pytest.fixture()
def session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db


def seller(session: Session, shop_name: str, status: str = "published") -> str:
    user_id = uuid4()
    profile = SellerProfileModel(
        id=str(uuid4()),
        user_id=str(user_id),
        name=shop_name,
        shop_name=shop_name,
        slug=shop_name.lower().replace(" ", "-"),
        bio="",
        contact_info={"email": "seller@example.com"},
        status=status,
        created_at=make_user().created_at,
        updated_at=make_user().updated_at,
    )
    session.add(profile)
    session.commit()
    return profile.id


def product(
    seller_id: str,
    title: str,
    description: str = "Description",
    price_minor_units: int = 1999,
    currency: str = "EUR",
    category: str = "cases",
    status: str = "active",
    days_old: int = 0,
) -> Product:
    created = datetime.now(timezone.utc) - timedelta(days=days_old)
    return Product(
        id=uuid4(),
        seller_profile_id=UUID(seller_id),
        title=title,
        description=description,
        price_minor_units=price_minor_units,
        currency=currency,
        stock_quantity=5,
        category=category,
        images=("https://cdn.example.com/a.jpg",),
        status=status,
        created_at=created,
        updated_at=created,
    )


def seed(session: Session) -> tuple[SqlAlchemyProductRepository, str]:
    repo = SqlAlchemyProductRepository(session)
    seller_id = seller(session, "Alice Cases")
    repo.add(product(seller_id, "Slim Phone Case", "A slim protective case", days_old=3))
    repo.add(product(seller_id, "Fast Charger", "USB-C charging cable", 2500, "EUR", "chargers", days_old=1))
    repo.add(product(seller_id, "Budget Case", "Cheap case", 500, "EUR", "cases", days_old=2))
    return repo, seller_id


def test_search_matches_title_and_description_case_insensitively(session: Session) -> None:
    repo, _ = seed(session)

    title_matches = repo.search_public(CatalogQuery.from_params(q="charger"))
    description_matches = repo.search_public(CatalogQuery.from_params(q="PROTECTIVE"))

    assert [item.product.title for item in title_matches] == ["Fast Charger"]
    assert [item.product.title for item in description_matches] == ["Slim Phone Case"]


def test_search_escapes_sql_wildcards(session: Session) -> None:
    repo, seller_id = seed(session)
    repo.add(product(seller_id, "100% Case", "Special"))

    assert [item.product.title for item in repo.search_public(CatalogQuery.from_params(q="100%"))] == [
        "100% Case"
    ]
    # Escaped '%' is a literal character, not a match-everything wildcard.
    assert [
        item.product.title for item in repo.search_public(CatalogQuery.from_params(q="%"))
    ] == ["100% Case"]


def test_category_and_price_filters(session: Session) -> None:
    repo, _ = seed(session)

    cases = repo.search_public(CatalogQuery.from_params(category="CASES"))
    priced = repo.search_public(
        CatalogQuery.from_params(min_price="10.00", max_price="20.00", currency="EUR")
    )

    assert {item.product.title for item in cases} == {"Slim Phone Case", "Budget Case"}
    assert [item.product.title for item in priced] == ["Slim Phone Case"]


def test_currency_filter_excludes_other_currencies(session: Session) -> None:
    repo, seller_id = seed(session)
    repo.add(product(seller_id, "Yen Case", "Japan", 1000, "JPY", "cases"))

    eur = repo.search_public(CatalogQuery.from_params(currency="EUR"))

    assert all(item.product.currency == "EUR" for item in eur)
    assert "Yen Case" not in {item.product.title for item in eur}


def test_archived_and_unpublished_sellers_are_excluded(session: Session) -> None:
    repo, seller_id = seed(session)
    repo.add(product(seller_id, "Archived Case", "Old", status="archived"))
    hidden_seller = seller(session, "Hidden Shop", status="suspended")
    repo.add(product(hidden_seller, "Hidden Case", "Hidden"))

    titles = {item.product.title for item in repo.search_public(CatalogQuery.from_params())}

    assert "Archived Case" not in titles
    assert "Hidden Case" not in titles
    assert "Slim Phone Case" in titles


def test_pagination_total_and_ordering(session: Session) -> None:
    repo, _ = seed(session)

    page_one = repo.search_public(CatalogQuery.from_params(page=1, page_size=2))
    page_two = repo.search_public(CatalogQuery.from_params(page=2, page_size=2))
    total = repo.count_public(CatalogQuery.from_params())

    assert total == 3
    assert len(page_one) == 2
    assert len(page_two) == 1
    assert [item.product.title for item in page_one] == ["Fast Charger", "Budget Case"]
    assert [item.product.title for item in page_two] == ["Slim Phone Case"]


def test_public_detail_returns_item_with_shop_name(session: Session) -> None:
    repo, _ = seed(session)
    matches = repo.search_public(CatalogQuery.from_params(q="charger"))

    item = repo.get_public_by_id(matches[0].product.id)

    assert item is not None
    assert item.shop_name == "Alice Cases"
    assert "seller_profile_id" not in item.api_view()
