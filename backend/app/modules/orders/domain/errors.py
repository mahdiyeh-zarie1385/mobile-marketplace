"""Order domain validation errors."""

from app.modules.identity.domain.errors import IdentityError


class OrderError(IdentityError):
    code = "ORDER_ERROR"
    status_code = 400


class OrderValidationError(OrderError):
    code = "VALIDATION_ERROR"
    status_code = 422


class OrderNotFoundError(OrderError):
    code = "ORDER_NOT_FOUND"
    status_code = 404
