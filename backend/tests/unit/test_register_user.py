"""Red tests for the registration use case (written before implementation)."""

import pytest

from app.modules.identity.application.register_user import RegisterUser
from app.modules.identity.domain.errors import EmailAlreadyExistsError, ValidationError
from tests.fakes import FakePasswordHasher, FakeUserRepository


def test_register_normalizes_email_and_hashes_password() -> None:
    repo = FakeUserRepository()
    hasher = FakePasswordHasher(hash_value="argon2id$hash")
    use_case = RegisterUser(repository=repo, password_hasher=hasher)

    user = use_case.execute("  Buyer@Example.COM ", "correct-password")

    assert user.email == "buyer@example.com"
    assert user.password_hash == "argon2id$hash"
    assert hasher.hashed_inputs == ["correct-password"]
    assert repo.get_by_email("BUYER@example.com") is user


def test_register_rejects_duplicate_email() -> None:
    repo = FakeUserRepository()
    use_case = RegisterUser(repository=repo, password_hasher=FakePasswordHasher())

    use_case.execute("buyer@example.com", "password-one")

    with pytest.raises(EmailAlreadyExistsError):
        use_case.execute("BUYER@example.com", "password-two")
    assert len(repo.added) == 1


@pytest.mark.parametrize("email", ["", "not-an-email", "buyer@", "@example.com"])
def test_register_rejects_invalid_email(email: str) -> None:
    repo = FakeUserRepository()
    use_case = RegisterUser(repository=repo, password_hasher=FakePasswordHasher())

    with pytest.raises(ValidationError):
        use_case.execute(email, "valid-password")
    assert repo.added == []


@pytest.mark.parametrize("password", ["", "short", "   ", "x" * 129])
def test_register_rejects_invalid_password(password: str) -> None:
    repo = FakeUserRepository()
    hasher = FakePasswordHasher()
    use_case = RegisterUser(repository=repo, password_hasher=hasher)

    with pytest.raises(ValidationError):
        use_case.execute("buyer@example.com", password)
    assert repo.added == []
    assert hasher.hashed_inputs == []


def test_new_user_starts_unverified_with_buyer_role() -> None:
    repo = FakeUserRepository()
    use_case = RegisterUser(repository=repo, password_hasher=FakePasswordHasher())

    user = use_case.execute("new@example.com", "valid-password")

    assert user.email_verified is False
    assert user.roles == ("buyer",)
    assert user.status == "active"
