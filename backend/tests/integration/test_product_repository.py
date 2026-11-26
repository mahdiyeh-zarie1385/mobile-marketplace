"""Red tests for the SQLAlchemy product repository."""

from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import Base
from app.modules.catalog.domain.errors import ProductValidationError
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


def product(seller_id: object, title: str = "Phone Case") -> Product:
    return Product(
        id=uuid4(),
        seller_profile_id=seller_id,
        title=title,
        description="A case.",
        price_minor_units=1999,
        currency="EUR",
        stock_quantity=5,
        category="cases",
        images=("https://cdn.example.com/a.jpg",),
        status="active",
        created_at=make_user().created_at,
        updated_at=make_user().updated_at,
    )


def test_add_and_get_by_id(session: Session) -> None:
    repo = SqlAlchemyProductRepository(session)
    seller_id = uuid4()

    saved = repo.add(product(seller_id))

    assert repo.get_by_id(saved.id) == saved
    assert repo.get_by_id_for_seller(saved.id, seller_id) == saved


def test_list_active_by_seller_excludes_other_sellers_and_archived(session: Session) -> None:
    repo = SqlAlchemyProductRepository(session)
    seller_id = uuid4()
    repo.add(product(seller_id, "First"))
    repo.add(product(uuid4(), "Other"))
    archived = product(seller_id, "Archived")
    archived.status = "archived"
    repo.add(archived)

    titles = [p.title for p in repo.list_active_by_seller(seller_id, 10, 0)]

    assert titles == ["First"]


def test_negative_stock_is_rejected_by_the_database(session: Session) -> None:
    repo = SqlAlchemyProductRepository(session)
    bad = product(uuid4())
    bad.stock_quantity = -1

    with pytest.raises(ProductValidationError) as exc_info:
        repo.add(bad)

    # The database constraint is what actually rejects the invalid row.
    assert isinstance(exc_info.value.__cause__, IntegrityError)


def test_update_and_archive_persist_changes(session: Session) -> None:
    repo = SqlAlchemyProductRepository(session)
    seller_id = uuid4()
    saved = repo.add(product(seller_id))

    saved.title = "Updated"
    saved.status = "archived"
    repo.update(saved)

    found = repo.get_by_id(saved.id)
    assert found is not None
    assert found.title == "Updated"
    assert found.status == "archived"
