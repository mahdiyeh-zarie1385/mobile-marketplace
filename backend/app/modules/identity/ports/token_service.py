"""Port for issuing and validating access tokens."""

from typing import Any, Protocol, runtime_checkable

from app.modules.identity.domain.user import User


@runtime_checkable
class TokenService(Protocol):
    def issue_access_token(self, user: User) -> str: ...

    def decode_access_token(self, token: str) -> dict[str, Any]: ...
