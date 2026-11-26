"""Argon2id password hashing adapter."""

from argon2 import PasswordHasher as Argon2Engine
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.modules.identity.ports.password_hasher import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self._engine = Argon2Engine(
            time_cost=2,
            memory_cost=102_400,
            parallelism=8,
            hash_len=32,
            salt_len=16,
        )

    def hash(self, raw_password: str) -> str:
        return self._engine.hash(raw_password)

    def verify(self, raw_password: str, password_hash: str) -> bool:
        try:
            return bool(self._engine.verify(password_hash, raw_password))
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False
