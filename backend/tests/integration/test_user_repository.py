"""Red tests for the SQLAlchemy user repository (written before implementation)."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.infrastructure.database import Base
from app.modules.identity.domain.errors import EmailAlreadyExistsError
from app.modules.identity.domain.user import User
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from tests.fakes import make_user


@pytest.fixture()
def repository() -> SqlAlchemyUserRepository:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield SqlAlchemyUserRepository(session)  # type: ignore[misc]


def test_add_and_find_user_by_normalized_email(
    repository: SqlAlchemyUserRepository,
) -> None:
    user = make_user(email="Buyer@Example.com")

    repository.add(user)

    found = repository.get_by_email("  buyer@EXAMPLE.com  ")
    assert found is not None
    assert found.email == "buyer@example.com"
    assert found.id == user.id


def test_duplicate_email_is_rejected(repository: SqlAlchemyUserRepository) -> None:
    repository.add(make_user(email="buyer@example.com"))

    with pytest.raises(EmailAlreadyExistsError):
        repository.add(make_user(email="BUYER@example.com"))


def test_find_by_id_returns_none_for_unknown_user(
    repository: SqlAlchemyUserRepository,
) -> None:
    assert repository.get_by_id("00000000-0000-0000-0000-000000000000") is None


def test_stored_user_keeps_status_roles_and_verification_flag(
    repository: SqlAlchemyUserRepository,
) -> None:
    user = User(
        id=make_user().id,
        email="seller@example.com",
        password_hash="argon2id$hash",
        status="disabled",
        roles=("seller", "buyer"),
        email_verified=True,
        created_at=make_user().created_at,
        updated_at=make_user().updated_at,
    )

    repository.add(user)
    found = repository.get_by_email("seller@example.com")

    assert found is not None
    assert found.status == "disabled"
    assert found.roles == ("seller", "buyer")
    assert found.email_verified is True
