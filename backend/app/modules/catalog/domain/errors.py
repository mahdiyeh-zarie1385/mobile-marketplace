"""Product domain errors using the shared error envelope."""

from app.modules.identity.domain.errors import IdentityError


class ProductError(IdentityError):
    code = "PRODUCT_ERROR"
    status_code = 400


class ProductValidationError(ProductError):
    code = "VALIDATION_ERROR"
    status_code = 422


class ProductNotFoundError(ProductError):
    code = "PRODUCT_NOT_FOUND"
    status_code = 404


class ProductForbiddenError(ProductError):
    code = "PRODUCT_FORBIDDEN"
    status_code = 403
