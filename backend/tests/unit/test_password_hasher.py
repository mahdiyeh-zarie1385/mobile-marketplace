"""Red tests for password hashing (written before implementation)."""

from app.modules.identity.infrastructure.argon2_password_hasher import Argon2PasswordHasher


def test_hash_does_not_return_plaintext() -> None:
    hasher = Argon2PasswordHasher()

    result = hasher.hash("correct horse battery staple")

    assert result != "correct horse battery staple"
    assert result.startswith("$argon2id$")


def test_verify_accepts_correct_password() -> None:
    hasher = Argon2PasswordHasher()
    stored = hasher.hash("s3cret-password")

    assert hasher.verify("s3cret-password", stored) is True


def test_verify_rejects_wrong_password() -> None:
    hasher = Argon2PasswordHasher()
    stored = hasher.hash("s3cret-password")

    assert hasher.verify("wrong-password", stored) is False


def test_same_password_produces_different_hashes() -> None:
    hasher = Argon2PasswordHasher()

    first = hasher.hash("same-password")
    second = hasher.hash("same-password")

    assert first != second
