"""Red contract test: OpenAPI must describe the auth API (written before implementation)."""

from app.main import create_app


def test_openapi_documents_auth_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/users/me" in paths
    assert "post" in schema["paths"]["/api/v1/auth/login"]
