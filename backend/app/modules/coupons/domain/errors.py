"""Coupon errors with stable codes."""

from app.modules.identity.domain.errors import IdentityError


class CouponError(IdentityError):
    code = "COUPON_ERROR"
    status_code = 400


class CouponValidationError(CouponError):
    code = "VALIDATION_ERROR"
    status_code = 422


class CouponNotFoundError(CouponError):
    code = "COUPON_NOT_FOUND"
    status_code = 404


class CouponInvalidError(CouponError):
    code = "COUPON_INVALID"
    status_code = 400
