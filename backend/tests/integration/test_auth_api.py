"""Red tests for the auth HTTP API (written before implementation)."""

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.core.config import Settings
from app.main import create_app
from app.modules.identity.infrastructure.jwt_token_service import JwtTokenService
from tests.fakes import FakePasswordHasher, FakeRateLimiter, FakeUserRepository, make_user


def build_settings() -> Settings:
    return Settings(
        jwt_secret="test-secret-value-long-enough-for-hs256-signing",
        jwt_issuer="marketplace",
        jwt_audience="marketplace-clients",
        access_token_ttl_seconds=900,
        rate_limit_per_minute=10,
        database_url="sqlite:///:memory:",
    )


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    shared_repo = FakeUserRepository()
    shared_hasher = FakePasswordHasher(hash_value="argon2id$hash")
    app.dependency_overrides[deps.get_settings] = build_settings
    app.dependency_overrides[deps.get_user_repository] = lambda: shared_repo
    app.dependency_overrides[deps.get_password_hasher] = lambda: shared_hasher
    app.dependency_overrides[deps.get_token_service] = lambda: JwtTokenService(
        build_settings()
    )
    app.dependency_overrides[deps.get_rate_limiter] = lambda: FakeRateLimiter()
    return TestClient(app)


def register(client: TestClient, email: str = "buyer@example.com", password: str = "valid-password"):
    return client.post("/api/v1/auth/register", json={"email": email, "password": password})


def login(client: TestClient, email: str = "buyer@example.com", password: str = "valid-password"):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_register_returns_201_without_exposing_password(client: TestClient) -> None:
    response = register(client, "  Buyer@Example.COM ")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "buyer@example.com"
    assert body["email_verified"] is False
    assert body["roles"] == ["buyer"]
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_returns_409(client: TestClient) -> None:
    register(client)
    response = register(client, "BUYER@example.com")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "AUTH_EMAIL_ALREADY_EXISTS"


def test_register_invalid_payload_returns_422(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register", json={"email": "bad", "password": "short"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_login_returns_access_token(client: TestClient) -> None:
    register(client)

    response = login(client, "BUYER@example.com")

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 900
    assert body["access_token"]
    assert body["user"]["email"] == "buyer@example.com"
    assert "password_hash" not in body["user"]


def test_login_wrong_password_is_generic_401(client: TestClient) -> None:
    register(client)
    response = login(client, password="wrong-password")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"


def test_login_unknown_email_matches_wrong_password_response(client: TestClient) -> None:
    register(client)
    wrong_password = login(client, password="wrong-password").json()
    unknown_email = login(client, email="nobody@example.com").json()

    assert wrong_password == unknown_email


def test_users_me_requires_token(client: TestClient) -> None:
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def test_users_me_returns_only_own_data(client: TestClient) -> None:
    register(client)
    token = login(client).json()["access_token"]

    response = client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "buyer@example.com"
    assert "password_hash" not in body
    assert "password" not in body


def test_users_me_rejects_tampered_token(client: TestClient) -> None:
    register(client)
    token = login(client).json()["access_token"]
    header, payload, signature = token.split(".")
    tampered = f"{header}.{payload[:-2]}AA.{signature}"

    response = client.get(
        "/api/v1/users/me", headers={"Authorization": f"Bearer {tampered}"}
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTH_INVALID_TOKEN"


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_rate_limit_returns_429(client: TestClient) -> None:
    app = client.app
    assert app is not None

    class Limited:
        def check(self, key: str) -> None:
            from app.core.errors import RateLimitExceededError

            raise RateLimitExceededError("Too many attempts.")

    app.dependency_overrides[deps.get_rate_limiter] = lambda: Limited()

    response = login(client)

    assert response.status_code == 429
    assert response.json()["error"]["code"] == "AUTH_RATE_LIMITED"


def test_disabled_user_cannot_log_in(client: TestClient) -> None:
    repo = FakeUserRepository([make_user(status="disabled", password_hash="argon2id$hash")])
    assert client.app is not None
    client.app.dependency_overrides[deps.get_user_repository] = lambda: repo

    response = login(client)

    assert response.status_code == 401
