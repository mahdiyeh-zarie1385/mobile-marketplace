"""Login use case: authenticate and issue a short-lived access token."""

from dataclasses import dataclass

from app.modules.identity.domain.errors import InvalidCredentialsError, ValidationError
from app.modules.identity.domain.user import User
from app.modules.identity.domain.value_objects import Email
from app.modules.identity.ports.password_hasher import PasswordHasher
from app.modules.identity.ports.token_service import TokenService
from app.modules.identity.ports.user_repository import UserRepository

DUMMY_PASSWORD_HASH = (
    "$argon2id$v=19$m=102400,t=2,p=8$c2FsdHNhbHRzYWx0"
    "$c2FsdHNhbHRzYWx0c2FsdHNhbHRzYWx0"
)
GENERIC_FAILURE = "Invalid email or password."


@dataclass(frozen=True)
class AuthResult:
    access_token: str
    token_type: str
    expires_in: int
    user: User


class LoginUser:
    def __init__(
        self,
        repository: UserRepository,
        password_hasher: PasswordHasher,
        token_service: TokenService,
        token_ttl_seconds: int = 900,
    ) -> None:
        self._repository = repository
        self._password_hasher = password_hasher
        self._token_service = token_service
        self._token_ttl_seconds = token_ttl_seconds

    def execute(self, email: str, password: str) -> AuthResult:
        try:
            validated_email = Email(email)
        except ValidationError as exc:
            raise InvalidCredentialsError(GENERIC_FAILURE) from exc

        user = self._repository.get_by_email(str(validated_email))
        if user is None or not user.is_active:
            # Equalize the failure path to avoid revealing whether an email exists.
            self._password_hasher.verify(password, DUMMY_PASSWORD_HASH)
            raise InvalidCredentialsError(GENERIC_FAILURE)

        if not self._password_hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError(GENERIC_FAILURE)

        return AuthResult(
            access_token=self._token_service.issue_access_token(user),
            token_type="bearer",
            expires_in=self._token_ttl_seconds,
            user=user,
        )
