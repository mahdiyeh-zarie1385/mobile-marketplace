"""Red contract test: OpenAPI must describe the auth API (written before implementation)."""

from app.main import create_app


def test_openapi_documents_auth_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/users/me" in paths
    assert "post" in schema["paths"]["/api/v1/auth/login"]


def test_openapi_documents_seller_profile_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/sellers/me" in paths
    assert "/api/v1/sellers/{slug}" in paths
    assert "post" in schema["paths"]["/api/v1/sellers/me"]
    assert "put" in schema["paths"]["/api/v1/sellers/me"]
    assert "get" in schema["paths"]["/api/v1/sellers/{slug}"]


def test_openapi_documents_product_management_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/products" in paths
    assert "/api/v1/products/{product_id}" in paths
    assert "/api/v1/sellers/me/products" in paths
    assert "post" in schema["paths"]["/api/v1/products"]
    assert "delete" in schema["paths"]["/api/v1/products/{product_id}"]


def test_openapi_documents_public_catalog_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/catalog/products" in paths
    assert "/api/v1/catalog/products/{product_id}" in paths
    assert "get" in schema["paths"]["/api/v1/catalog/products"]


def test_openapi_documents_admin_endpoints() -> None:
    schema = create_app().openapi()

    paths = set(schema["paths"])
    assert "/api/v1/admin/users" in paths
    assert "/api/v1/admin/sellers" in paths
    assert "/api/v1/admin/products" in paths
    assert "/api/v1/admin/sellers/{seller_id}/approve" in paths
    assert "/api/v1/admin/sellers/{seller_id}/reject" in paths
