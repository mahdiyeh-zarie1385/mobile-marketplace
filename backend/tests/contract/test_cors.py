"""CORS contract tests for browser-based login/register requests."""

import pytest
from fastapi.testclient import TestClient

import app.api.dependencies as deps
from app.main import create_app
from tests.fakes import FakeUserRepository

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
]
AUTH_PATHS = ["/api/v1/auth/register", "/api/v1/auth/login"]


@pytest.mark.parametrize("origin", ALLOWED_ORIGINS)
@pytest.mark.parametrize("path", AUTH_PATHS)
def test_auth_preflight_is_allowed(origin: str, path: str) -> None:
    response = TestClient(create_app()).options(
        path,
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        },
    )

    assert response.status_code in (200, 204)
    assert response.headers["access-control-allow-origin"] == origin
    assert response.headers["access-control-allow-credentials"] == "true"
    assert "POST" in response.headers["access-control-allow-methods"]


def test_auth_post_response_includes_cors_header() -> None:
    origin = "http://localhost:5173"
    app = create_app()
    app.dependency_overrides[deps.get_user_repository] = lambda: FakeUserRepository()

    response = TestClient(app).post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "wrong-password"},
        headers={"Origin": origin},
    )

    assert response.status_code == 401
    assert response.headers.get("access-control-allow-origin") == origin
