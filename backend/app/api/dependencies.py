"""FastAPI dependency wiring at the module boundary."""

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Header

from app.core.config import Settings, load_settings
from app.infrastructure.database import create_session_factory
from app.modules.admin.domain.errors import AdminForbiddenError
from app.modules.ai.infrastructure.gemini_provider import GeminiProvider
from app.modules.ai.infrastructure.local_provider import LocalAiProvider
from app.modules.ai.ports.ai_provider import AiTextProvider
from app.modules.admin.domain.roles import ADMIN_ROLE
from app.modules.admin.infrastructure.sqlalchemy_audit_log_repository import (
    SqlAlchemyAuditLogRepository,
)
from app.modules.admin.ports.audit_log_repository import AuditLogRepository
from app.modules.catalog.domain.errors import ProductForbiddenError
from app.modules.coupons.infrastructure.sqlalchemy_coupon_repository import (
    SqlAlchemyCouponRepository,
)
from app.modules.coupons.ports.coupon_repository import CouponRepository
from app.modules.catalog.infrastructure.sqlalchemy_product_repository import (
    SqlAlchemyProductRepository,
)
from app.modules.catalog.ports.product_repository import ProductRepository
from app.modules.identity.application.login_user import LoginUser
from app.modules.identity.application.register_user import RegisterUser
from app.modules.identity.domain.errors import InvalidTokenError
from app.modules.identity.domain.errors import IdentityError
from app.modules.identity.domain.user import User
from app.modules.sellers.application.get_seller_profile import GetSellerProfile
from app.modules.identity.infrastructure.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from app.modules.identity.infrastructure.in_memory_rate_limiter import (
    InMemoryRateLimiter,
)
from app.modules.identity.infrastructure.jwt_token_service import JwtTokenService
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from app.modules.identity.ports.password_hasher import PasswordHasher
from app.modules.identity.ports.rate_limiter import RateLimiter
from app.modules.identity.ports.token_service import TokenService
from app.modules.identity.ports.user_repository import UserRepository
from app.modules.sellers.infrastructure.sqlalchemy_seller_profile_store import (
    SqlAlchemySellerProfileStore,
)
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


def get_settings() -> Settings:
    return load_settings()


@lru_cache(maxsize=1)
def cached_password_hasher() -> PasswordHasher:
    return Argon2PasswordHasher()


@lru_cache(maxsize=1)
def cached_rate_limiter(limit_per_minute: int) -> RateLimiter:
    return InMemoryRateLimiter(limit_per_minute)


def get_password_hasher() -> PasswordHasher:
    return cached_password_hasher()


def get_token_service(settings: Annotated[Settings, Depends(get_settings)]) -> TokenService:
    return JwtTokenService(settings)


def get_user_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[UserRepository]:
    factory = create_session_factory(settings)
    with factory() as session:
        yield SqlAlchemyUserRepository(session)


def get_rate_limiter(
    settings: Annotated[Settings, Depends(get_settings)],
) -> RateLimiter:
    return cached_rate_limiter(settings.rate_limit_per_minute)


def get_seller_profile_store(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[SellerProfileStore]:
    factory = create_session_factory(settings)
    with factory() as session:
        yield SqlAlchemySellerProfileStore(session)


def get_product_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[ProductRepository]:
    factory = create_session_factory(settings)
    with factory() as session:
        yield SqlAlchemyProductRepository(session)


def get_current_seller_profile(
    current_user: Annotated[User, Depends(get_current_user)],
    seller_store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
) -> dict[str, object]:
    if "seller" not in current_user.roles:
        raise ProductForbiddenError("A seller profile is required for this action.")
    try:
        return GetSellerProfile(seller_store).by_user_id(current_user.id)
    except IdentityError as exc:
        raise ProductForbiddenError("A seller profile is required for this action.") from exc


def get_register_use_case(
    repository: Annotated[UserRepository, Depends(get_user_repository)],
    password_hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
) -> RegisterUser:
    return RegisterUser(repository=repository, password_hasher=password_hasher)


def get_login_use_case(
    repository: Annotated[UserRepository, Depends(get_user_repository)],
    password_hasher: Annotated[PasswordHasher, Depends(get_password_hasher)],
    token_service: Annotated[TokenService, Depends(get_token_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> LoginUser:
    return LoginUser(
        repository=repository,
        password_hasher=password_hasher,
        token_service=token_service,
        token_ttl_seconds=settings.access_token_ttl_seconds,
    )


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    token_service: TokenService = Depends(get_token_service),
    repository: UserRepository = Depends(get_user_repository),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise InvalidTokenError("A bearer access token is required.")
    token = authorization.removeprefix("Bearer ").strip()
    claims = token_service.decode_access_token(token)
    user_id = claims.get("sub")
    user = repository.get_by_id(str(user_id))
    if user is None or not user.is_active:
        raise InvalidTokenError("Access token is invalid or expired.")
    return user


def get_coupon_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[CouponRepository]:
    factory = create_session_factory(settings)
    with factory() as session:
        yield SqlAlchemyCouponRepository(session)


def get_ai_provider(
    settings: Annotated[Settings, Depends(get_settings)],
) -> AiTextProvider:
    rates = {
        "EUR": settings.toman_rate_eur,
        "USD": settings.toman_rate_usd,
        "JPY": settings.toman_rate_jpy,
    }
    if settings.gemini_api_key:
        return GeminiProvider(settings, rates)
    return LocalAiProvider(rates)


def require_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if ADMIN_ROLE not in current_user.roles:
        raise AdminForbiddenError("Administrator access is required.")
    return current_user


def get_audit_log_repository(
    settings: Annotated[Settings, Depends(get_settings)],
) -> Iterator[AuditLogRepository]:
    factory = create_session_factory(settings)
    with factory() as session:
        yield SqlAlchemyAuditLogRepository(session)
