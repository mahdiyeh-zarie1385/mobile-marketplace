"""Bounded in-memory rate limiter for the first release.

This is intentionally simple. A shared store is required before horizontal
scaling and is tracked as production-hardening follow-up work.
"""

from collections import defaultdict, deque
from time import monotonic

from app.core.errors import RateLimitExceededError
from app.modules.identity.ports.rate_limiter import RateLimiter

WINDOW_SECONDS = 60.0


class InMemoryRateLimiter(RateLimiter):
    def __init__(self, limit_per_minute: int) -> None:
        self._limit = limit_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = monotonic()
        hits = self._hits[key]
        while hits and now - hits[0] >= WINDOW_SECONDS:
            hits.popleft()
        if len(hits) >= self._limit:
            raise RateLimitExceededError()
        hits.append(now)
