"""Registration use case: validate, hash, persist."""

from app.modules.identity.domain.user import User
from app.modules.identity.domain.value_objects import Email, validate_password
from app.modules.identity.ports.password_hasher import PasswordHasher
from app.modules.identity.ports.user_repository import UserRepository


class RegisterUser:
    def __init__(
        self, repository: UserRepository, password_hasher: PasswordHasher
    ) -> None:
        self._repository = repository
        self._password_hasher = password_hasher

    def execute(self, email: str, password: str) -> User:
        validated_email = Email(email)
        validate_password(password)
        password_hash = self._password_hasher.hash(password)
        user = User.register(validated_email, password_hash)
        return self._repository.add(user)
