"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.admin import router as admin_router
from app.api.v1.ai import router as ai_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cart import router as cart_router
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


# Explicit origins are used instead of "*" because browsers reject
# wildcard origins when credentials (cookies/Authorization) are allowed.
ALLOWED_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
]


def create_app() -> FastAPI:
    app = FastAPI(title="Mobile Phone Accessories Marketplace API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(IdentityError, identity_error_handler)
    app.add_exception_handler(RateLimitExceededError, rate_limit_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
    app.include_router(auth_router)
    app.include_router(users_router)
    app.include_router(sellers_router)
    app.include_router(products_router)
    app.include_router(catalog_router)
    app.include_router(admin_router)
    app.include_router(ai_router)
    app.include_router(cart_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
