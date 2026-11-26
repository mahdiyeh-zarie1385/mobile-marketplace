"""Red tests for the SQLAlchemy seller profile store (written before implementation)."""

from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.infrastructure.database import Base
from app.modules.identity.domain.value_objects import Email
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from app.modules.sellers.domain.errors import SellerProfileAlreadyExistsError
from app.modules.sellers.domain.seller_profile import SellerProfile
from app.modules.sellers.infrastructure.sqlalchemy_seller_profile_store import (
    SqlAlchemySellerProfileStore,
)
from app.modules.identity.domain.user import User
from tests.fakes import make_user


@pytest.fixture()
def session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db


def profile(user_id: object, shop_name: str = "Alice Cases", slug: str = "alice-cases") -> SellerProfile:
    return SellerProfile(
        id=uuid4(),
        user_id=user_id,
        name="Alice",
        shop_name=shop_name,
        slug=slug,
        bio="Bio",
        contact_info={"email": "alice@example.com"},
        status="published",
        created_at=make_user().created_at,
        updated_at=make_user().updated_at,
    )


def test_add_and_find_by_user_id_and_slug(session: Session) -> None:
    store = SqlAlchemySellerProfileStore(session)
    user_id = uuid4()

    saved = store.add(profile(user_id), grant_seller_role=False)

    assert store.get_by_user_id(user_id) == saved
    assert store.get_by_slug("alice-cases") == saved


def test_duplicate_user_id_is_rejected(session: Session) -> None:
    store = SqlAlchemySellerProfileStore(session)
    user_id = uuid4()
    store.add(profile(user_id), grant_seller_role=False)

    with pytest.raises(SellerProfileAlreadyExistsError):
        store.add(profile(user_id, slug="other-shop"), grant_seller_role=False)


def test_duplicate_slug_is_rejected(session: Session) -> None:
    store = SqlAlchemySellerProfileStore(session)
    store.add(profile(uuid4()), grant_seller_role=False)

    with pytest.raises(SellerProfileAlreadyExistsError):
        store.add(profile(uuid4(), shop_name="Other Shop"), grant_seller_role=False)


def test_add_grants_seller_role_to_user(session: Session) -> None:
    store = SqlAlchemySellerProfileStore(session)
    users = SqlAlchemyUserRepository(session)
    user = User.register(Email("alice@example.com"), "argon2id$hash")
    users.add(user)

    store.add(profile(user.id))

    stored_user = users.get_by_email("alice@example.com")
    assert stored_user is not None
    assert "seller" in stored_user.roles


def test_public_projection_excludes_private_fields(session: Session) -> None:
    store = SqlAlchemySellerProfileStore(session)
    user_id = uuid4()
    store.add(profile(user_id), grant_seller_role=False)

    public = store.get_by_slug("alice-cases").public_view()  # type: ignore[union-attr]

    assert public["shop_name"] == "Alice Cases"
    assert "user_id" not in public
    assert "status" not in public
