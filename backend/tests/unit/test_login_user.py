"""Red tests for the login use case (written before implementation)."""

import pytest

from app.modules.identity.application.login_user import LoginUser
from app.modules.identity.domain.errors import InvalidCredentialsError
from tests.fakes import (
    FakePasswordHasher,
    FakeTokenService,
    FakeUserRepository,
    make_user,
)


def build_use_case(password_hash: str = "argon2id$hash") -> LoginUser:
    user = make_user(password_hash=password_hash)
    repo = FakeUserRepository([user])
    hasher = FakePasswordHasher(
        hash_value=password_hash, valid_password="correct-password"
    )
    tokens = FakeTokenService()
    return LoginUser(repository=repo, password_hasher=hasher, token_service=tokens)


def test_correct_credentials_issue_token() -> None:
    use_case = build_use_case()

    result = use_case.execute("  BUYER@example.com ", "correct-password")

    assert result.access_token == "signed.jwt.token"
    assert result.token_type == "bearer"
    assert result.expires_in > 0
    assert result.user.email == "buyer@example.com"
    assert "password_hash" not in result.user.public_view()


def test_wrong_password_and_unknown_email_are_indistinguishable() -> None:
    wrong_password = build_use_case()
    unknown_email = build_use_case()

    with pytest.raises(InvalidCredentialsError) as wrong:
        wrong_password.execute("buyer@example.com", "wrong-password")
    with pytest.raises(InvalidCredentialsError) as unknown:
        unknown_email.execute("nobody@example.com", "any-password")

    assert str(wrong.value) == str(unknown.value)
    assert wrong.value.code == unknown.value.code == "AUTH_INVALID_CREDENTIALS"


def test_disabled_user_cannot_log_in() -> None:
    disabled_user = make_user(password_hash="argon2id$hash", status="disabled")
    use_case = LoginUser(
        repository=FakeUserRepository([disabled_user]),
        password_hasher=FakePasswordHasher(hash_value="argon2id$hash"),
        token_service=FakeTokenService(),
    )

    with pytest.raises(InvalidCredentialsError):
        use_case.execute("buyer@example.com", "correct-password")


def test_login_uses_stored_roles_for_token_claims() -> None:
    tokens = FakeTokenService()
    user = make_user(password_hash="argon2id$hash", roles=("buyer", "seller"))
    repo = FakeUserRepository([user])
    use_case = LoginUser(
        repository=repo,
        password_hasher=FakePasswordHasher(
            hash_value="argon2id$hash", valid_password="correct-password"
        ),
        token_service=tokens,
    )

    use_case.execute("buyer@example.com", "correct-password")

    assert tokens.issued_for == [user]


@pytest.mark.parametrize("email", ["", "not-an-email"])
def test_login_rejects_malformed_email_before_lookup(email: str) -> None:
    use_case = build_use_case()

    with pytest.raises(InvalidCredentialsError):
        use_case.execute(email, "correct-password")
