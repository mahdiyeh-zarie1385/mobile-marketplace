"""Mapping from domain entities to API schemas (no ORM leakage)."""

from app.api.v1.schemas import UserResponse
from app.modules.identity.domain.user import User


def to_user_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,  # type: ignore[arg-type]
        email=user.email,
        roles=list(user.roles),
        email_verified=user.email_verified,
        status=user.status,
        created_at=user.created_at,
    )
