"""Current-user endpoint. Identity comes only from the verified token."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.api.v1.mappers import to_user_response
from app.api.v1.schemas import UserResponse
from app.modules.identity.domain.user import User

router = APIRouter(prefix="/api/v1", tags=["users"])


@router.get("/users/me", response_model=UserResponse)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    return to_user_response(current_user)
