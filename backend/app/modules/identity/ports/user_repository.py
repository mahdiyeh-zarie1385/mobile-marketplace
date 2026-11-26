"""Port for user persistence."""

from typing import Protocol, runtime_checkable

from app.modules.identity.domain.user import User


@runtime_checkable
class UserRepository(Protocol):
    def add(self, user: User) -> User: ...

    def get_by_email(self, email: str) -> User | None: ...

    def get_by_id(self, user_id: object) -> User | None: ...
