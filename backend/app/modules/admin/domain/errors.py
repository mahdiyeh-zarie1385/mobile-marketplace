"""Admin domain errors using the shared error envelope."""

from app.modules.identity.domain.errors import IdentityError


class AdminError(IdentityError):
    code = "ADMIN_ERROR"
    status_code = 400


class AdminForbiddenError(AdminError):
    code = "ADMIN_FORBIDDEN"
    status_code = 403


class AdminNotFoundError(AdminError):
    code = "ADMIN_NOT_FOUND"
    status_code = 404
