"""Identity value objects and input rules."""

from dataclasses import dataclass

from app.modules.identity.domain.errors import ValidationError

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


@dataclass(frozen=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if normalized.count("@") != 1:
            raise ValidationError("A valid email address is required.")
        local, domain = normalized.split("@")
        if not local or not domain or "." not in domain:
            raise ValidationError("A valid email address is required.")
        if any(character.isspace() for character in normalized):
            raise ValidationError("A valid email address is required.")
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value


def validate_password(raw_password: str) -> str:
    if (
        len(raw_password) < MIN_PASSWORD_LENGTH
        or len(raw_password) > MAX_PASSWORD_LENGTH
        or raw_password.strip() == ""
    ):
        raise ValidationError(
            f"Password must be between {MIN_PASSWORD_LENGTH} and "
            f"{MAX_PASSWORD_LENGTH} characters."
        )
    return raw_password
