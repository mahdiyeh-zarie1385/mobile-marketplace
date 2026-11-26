"""JWT access token adapter (HS256, short-lived, issuer/audience validated)."""

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

import jwt

from app.core.config import Settings
from app.modules.identity.domain.errors import InvalidTokenError
from app.modules.identity.domain.user import User
from app.modules.identity.ports.token_service import TokenService


class JwtTokenService(TokenService):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def issue_access_token(self, user: User) -> str:
        now = datetime.now(timezone.utc)
        payload: dict[str, Any] = {
            "sub": str(user.id),
            "roles": list(user.roles),
            "email_verified": user.email_verified,
            "iat": now,
            "exp": now + timedelta(seconds=self._settings.access_token_ttl_seconds),
            "jti": str(uuid4()),
            "iss": self._settings.jwt_issuer,
            "aud": self._settings.jwt_audience,
        }
        return jwt.encode(payload, self._settings.jwt_secret, algorithm="HS256")

    def decode_access_token(self, token: str) -> dict[str, Any]:
        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                self._settings.jwt_secret,
                algorithms=["HS256"],
                issuer=self._settings.jwt_issuer,
                audience=self._settings.jwt_audience,
                options={"require": ["exp", "iat", "sub", "jti"]},
            )
        except jwt.PyJWTError as exc:
            raise InvalidTokenError("Access token is invalid or expired.") from exc
        return claims
