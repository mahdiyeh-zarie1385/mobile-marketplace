"""One-time operator command to create/promote the Super Admin account.

Usage (from backend/):
    $env:SUPER_ADMIN_PASSWORD = "your-strong-password"
    python -m scripts.seed_super_admin

The password is never stored in source control; it is read from the environment.
"""

import os

from app.core.config import load_settings
from app.infrastructure.database import create_session_factory
from app.modules.admin.application.seed_super_admin import seed_super_admin
from app.modules.identity.infrastructure.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)

SUPER_ADMIN_EMAIL = "zariemahdiyeh@gmail.com"


def main() -> None:
    email = os.getenv("SUPER_ADMIN_EMAIL", SUPER_ADMIN_EMAIL)
    password = os.getenv("SUPER_ADMIN_PASSWORD")
    if not password:
        raise SystemExit(
            "SUPER_ADMIN_PASSWORD must be set in the environment before running."
        )

    factory = create_session_factory(load_settings())
    with factory() as session:
        user = seed_super_admin(
            SqlAlchemyUserRepository(session), Argon2PasswordHasher(), email, password
        )
    print(f"Super Admin ready: {user.email} (roles: {', '.join(user.roles)})")


if __name__ == "__main__":
    main()
