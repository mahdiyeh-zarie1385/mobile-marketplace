"""Create or promote the designated Super Admin account.

The password is supplied by the operator at runtime; it is never stored in code.
"""

from app.modules.admin.domain.errors import AdminNotFoundError
from app.modules.admin.domain.roles import ADMIN_ROLE
from app.modules.identity.domain.errors import ValidationError
from app.modules.identity.domain.user import User
from app.modules.identity.domain.value_objects import Email
from app.modules.identity.ports.password_hasher import PasswordHasher
from app.modules.identity.ports.user_repository import UserRepository


def seed_super_admin(
    repository: UserRepository,
    password_hasher: PasswordHasher,
    email: str,
    password: str,
) -> User:
    try:
        normalized = Email(email)
    except ValidationError as exc:
        raise AdminNotFoundError("Invalid super admin email.") from exc

    user = repository.get_by_email(str(normalized))
    if user is None:
        user = User.register(normalized, password_hasher.hash(password))
        repository.add(user)

    granted = repository.grant_role(user.id, ADMIN_ROLE)
    if granted is None:
        raise AdminNotFoundError("Super admin account could not be created.")
    return granted
