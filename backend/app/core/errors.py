"""Consistent HTTP error envelope and exception mapping."""

from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.modules.identity.domain.errors import IdentityError


class RateLimitExceededError(Exception):
    code = "AUTH_RATE_LIMITED"
    status_code = 429

    def __init__(self, message: str = "Too many attempts. Please try again later.") -> None:
        super().__init__(message)
        self.message = message


def error_response(code: str, message: str, status_code: int) -> JSONResponse:
    body: dict[str, Any] = {
        "error": {"code": code, "message": message, "field_errors": []}
    }
    return JSONResponse(status_code=status_code, content=body)


async def identity_error_handler(_: Request, exc: IdentityError) -> JSONResponse:
    return error_response(exc.code, exc.message, exc.status_code)


async def rate_limit_error_handler(_: Request, exc: RateLimitExceededError) -> JSONResponse:
    return error_response(exc.code, exc.message, exc.status_code)


async def request_validation_error_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    field_errors = [
        {"field": ".".join(str(p) for p in error["loc"]), "message": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "field_errors": field_errors,
            }
        },
    )
