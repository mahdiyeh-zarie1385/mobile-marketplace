"""Domain-level identity errors with stable machine-readable codes."""


class IdentityError(Exception):
    code: str = "AUTH_ERROR"
    status_code: int = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message


class ValidationError(IdentityError):
    code = "VALIDATION_ERROR"
    status_code = 422


class EmailAlreadyExistsError(IdentityError):
    code = "AUTH_EMAIL_ALREADY_EXISTS"
    status_code = 409


class InvalidCredentialsError(IdentityError):
    code = "AUTH_INVALID_CREDENTIALS"
    status_code = 401


class InvalidTokenError(IdentityError):
    code = "AUTH_INVALID_TOKEN"
    status_code = 401
