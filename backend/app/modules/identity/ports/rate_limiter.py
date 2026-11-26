"""Port for rate limiting authentication endpoints."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class RateLimiter(Protocol):
    def check(self, key: str) -> None: ...
