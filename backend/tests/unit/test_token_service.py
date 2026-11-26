"""Red tests for JWT access tokens (written before implementation)."""

import pytest

from app.core.config import Settings
from app.modules.identity.domain.errors import InvalidTokenError
from app.modules.identity.infrastructure.jwt_token_service import JwtTokenService
from tests.fakes import make_user


def settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "jwt_secret": "test-secret-value-long-enough-for-hs256-signing",
        "jwt_issuer": "marketplace",
        "jwt_audience": "marketplace-clients",
        "access_token_ttl_seconds": 900,
        "rate_limit_per_minute": 10,
        "database_url": "sqlite:///:memory:",
    }
    values.update(overrides)
    return Settings(**values)  # type: ignore[arg-type]


def test_issued_token_contains_required_claims() -> None:
    service = JwtTokenService(settings())
    user = make_user(roles=("buyer", "seller"), email_verified=True)

    token = service.issue_access_token(user)
    claims = service.decode_access_token(token)

    assert claims["sub"] == str(user.id)
    assert claims["roles"] == ["buyer", "seller"]
    assert claims["email_verified"] is True
    assert claims["iss"] == "marketplace"
    assert claims["aud"] == "marketplace-clients"
    assert claims["jti"]
    assert "exp" in claims and "iat" in claims


def test_token_expires_after_configured_ttl() -> None:
    service = JwtTokenService(settings(access_token_ttl_seconds=60))
    claims = service.decode_access_token(service.issue_access_token(make_user()))

    assert int(claims["exp"]) - int(claims["iat"]) == 60


def test_expired_token_is_rejected() -> None:
    service = JwtTokenService(settings(access_token_ttl_seconds=-10))

    token = service.issue_access_token(make_user())

    with pytest.raises(InvalidTokenError):
        service.decode_access_token(token)


def test_tampered_token_is_rejected() -> None:
    service = JwtTokenService(settings())
    token = service.issue_access_token(make_user())
    header, payload, signature = token.split(".")
    tampered = f"{header}.{payload[:-2]}AA.{signature}"

    with pytest.raises(InvalidTokenError):
        service.decode_access_token(tampered)


def test_token_with_wrong_issuer_or_audience_is_rejected() -> None:
    service = JwtTokenService(settings())
    token = service.issue_access_token(make_user())

    other_issuer = JwtTokenService(settings(jwt_issuer="other-issuer"))
    other_audience = JwtTokenService(settings(jwt_audience="other-audience"))

    with pytest.raises(InvalidTokenError):
        other_issuer.decode_access_token(token)
    with pytest.raises(InvalidTokenError):
        other_audience.decode_access_token(token)


def test_malformed_token_is_rejected() -> None:
    service = JwtTokenService(settings())

    with pytest.raises(InvalidTokenError):
        service.decode_access_token("not-a-jwt")


def test_each_token_has_unique_jti() -> None:
    service = JwtTokenService(settings())
    user = make_user()

    first = service.decode_access_token(service.issue_access_token(user))
    second = service.decode_access_token(service.issue_access_token(user))

    assert first["jti"] != second["jti"]
