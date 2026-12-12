"""AI feature errors."""

from app.modules.identity.domain.errors import IdentityError


class AiError(IdentityError):
    code = "AI_ERROR"
    status_code = 400


class AiUnavailableError(AiError):
    code = "AI_UNAVAILABLE"
    status_code = 503
