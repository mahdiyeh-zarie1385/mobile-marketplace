"""Port for user persistence."""

from typing import Protocol, runtime_checkable

from app.modules.identity.domain.user import User


@runtime_checkable
class UserRepository(Protocol):
    def add(self, user: User) -> User: ...

    def get_by_email(self, email: str) -> User | None: ...

    def get_by_id(self, user_id: object) -> User | None: ...

    def list_all(self, limit: int, offset: int) -> list[User]: ...

    def count_all(self) -> int: ...

    def grant_role(self, user_id: object, role: str) -> User | None: ...
