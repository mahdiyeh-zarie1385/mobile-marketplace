"""User aggregate: identity state, never password plaintext."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.modules.identity.domain.value_objects import Email

ACTIVE_STATUS = "active"
DISABLED_STATUS = "disabled"
DEFAULT_ROLES: tuple[str, ...] = ("buyer",)


@dataclass(slots=True)
class User:
    id: object
    email: str
    password_hash: str
    status: str = ACTIVE_STATUS
    roles: tuple[str, ...] = DEFAULT_ROLES
    email_verified: bool = False
    full_name: str | None = None
    seller_id: object | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def register(cls, email: Email, password_hash: str) -> "User":
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            email=str(email),
            password_hash=password_hash,
            status=ACTIVE_STATUS,
            roles=DEFAULT_ROLES,
            email_verified=False,
            created_at=now,
            updated_at=now,
        )

    @property
    def is_active(self) -> bool:
        return self.status == ACTIVE_STATUS

    def public_view(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "email": self.email,
            "roles": list(self.roles),
            "email_verified": self.email_verified,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }
