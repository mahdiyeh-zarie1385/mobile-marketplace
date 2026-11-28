"""Red tests for the one-time administrator bootstrap helper."""

import pytest

from app.modules.admin.application.seed_admin import seed_admin
from app.modules.admin.domain.errors import AdminNotFoundError
from tests.fakes import FakeUserRepository, make_user


def test_seed_admin_promotes_an_existing_user() -> None:
    repo = FakeUserRepository(
        [make_user(email="admin@example.com", roles=("buyer",))]
    )

    user = seed_admin(repo, " Admin@Example.com ")

    assert "admin" in user.roles
    assert "buyer" in user.roles


def test_seed_admin_is_idempotent() -> None:
    repo = FakeUserRepository([make_user(email="admin@example.com", roles=("admin",))])

    user = seed_admin(repo, "admin@example.com")

    assert user.roles.count("admin") == 1  # type: ignore[attr-defined]


def test_seed_admin_rejects_unknown_email() -> None:
    repo = FakeUserRepository()

    with pytest.raises(AdminNotFoundError):
        seed_admin(repo, "missing@example.com")
