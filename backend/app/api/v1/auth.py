"""HTTP concerns only: parsing, auth context, response mapping, status codes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.api.dependencies import (
    get_login_use_case,
    get_rate_limiter,
    get_register_use_case,
)
from app.api.v1.mappers import to_user_response
from app.api.v1.schemas import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from app.modules.identity.application.login_user import LoginUser
from app.modules.identity.application.register_user import RegisterUser
from app.modules.identity.ports.rate_limiter import RateLimiter

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _client_key(request: Request, action: str) -> str:
    host = request.client.host if request.client else "unknown"
    return f"{action}:{host}"


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    payload: RegisterRequest,
    request: Request,
    use_case: Annotated[RegisterUser, Depends(get_register_use_case)],
    limiter: Annotated[RateLimiter, Depends(get_rate_limiter)],
) -> UserResponse:
    limiter.check(_client_key(request, "register"))
    user = use_case.execute(payload.email, payload.password)
    return to_user_response(user)


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    use_case: Annotated[LoginUser, Depends(get_login_use_case)],
    limiter: Annotated[RateLimiter, Depends(get_rate_limiter)],
) -> LoginResponse:
    limiter.check(_client_key(request, "login"))
    result = use_case.execute(payload.email, payload.password)
    return LoginResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        expires_in=result.expires_in,
        user=to_user_response(result.user),
    )
