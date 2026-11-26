"""Seller profile domain errors, using the shared error envelope."""

from app.modules.identity.domain.errors import IdentityError


class SellerProfileError(IdentityError):
    code = "SELLER_PROFILE_ERROR"
    status_code = 400


class SellerValidationError(SellerProfileError):
    code = "VALIDATION_ERROR"
    status_code = 422


class SellerProfileAlreadyExistsError(SellerProfileError):
    code = "SELLER_PROFILE_ALREADY_EXISTS"
    status_code = 409


class SellerProfileNotFoundError(SellerProfileError):
    code = "SELLER_PROFILE_NOT_FOUND"
    status_code = 404
