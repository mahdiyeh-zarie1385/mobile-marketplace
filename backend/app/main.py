"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.products import router as products_router
from app.api.v1.sellers import router as sellers_router
from app.api.v1.users import router as users_router
from app.core.errors import (
    identity_error_handler,
    rate_limit_error_handler,
    request_validation_error_handler,
)
from app.core.errors import RateLimitExceededError
from app.modules.identity.domain.errors import IdentityError


def create_app() -> FastAPI:
    app = FastAPI(title="Mobile Phone Accessories Marketplace API", version="0.1.0")
    app.add_exception_handler(IdentityError, identity_error_handler)
    app.add_exception_handler(RateLimitExceededError, rate_limit_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(sellers_router)
    app.include_router(products_router)
    app.include_router(catalog_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
