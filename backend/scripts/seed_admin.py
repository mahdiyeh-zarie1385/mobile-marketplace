"""One-time operator command: promote an existing user to administrator.

Usage (from backend/):
    $env:ADMIN_EMAIL = "admin@example.com"
    python -m scripts.seed_admin
"""

import os

from app.core.config import load_settings
from app.infrastructure.database import create_session_factory
from app.modules.admin.application.seed_admin import seed_admin
from app.modules.identity.infrastructure.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


def main() -> None:
    email = os.getenv("ADMIN_EMAIL")
    if not email:
        raise SystemExit("ADMIN_EMAIL must be set to an existing registered user.")

    factory = create_session_factory(load_settings())
    with factory() as session:
        user = seed_admin(SqlAlchemyUserRepository(session), email)
    print(f"Administrator role granted to {user.email}")


if __name__ == "__main__":
    main()
