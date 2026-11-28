"""One-time administrator promotion helper (operator-run, never public)."""

from app.modules.admin.domain.errors import AdminNotFoundError
from app.modules.admin.domain.roles import ADMIN_ROLE
from app.modules.identity.domain.user import User
from app.modules.identity.ports.user_repository import UserRepository


def seed_admin(repository: UserRepository, email: str) -> User:
    normalized = email.strip().lower()
    user = repository.get_by_email(normalized)
    if user is None:
        raise AdminNotFoundError("No user exists for the configured admin email.")
    granted = repository.grant_role(user.id, ADMIN_ROLE)
    if granted is None:
        raise AdminNotFoundError("No user exists for the configured admin email.")
    return granted
