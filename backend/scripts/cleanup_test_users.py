"""Remove dummy/test accounts and their owned data.

Deletes users whose email ends with `@example.com`, plus any extra emails
listed in `CLEANUP_EXTRA_EMAILS` (comma-separated), together with their
seller profiles, products, and orders. Audit logs are append-only and kept.

Usage (from backend/):
    python -m scripts.cleanup_test_users
"""

import os

from app.core.config import load_settings
from app.infrastructure.database import create_session_factory
from sqlalchemy import bindparam, text


def main() -> None:
    def in_ids(query: str):
        return text(query).bindparams(bindparam("ids", expanding=True))

    factory = create_session_factory(load_settings())
    with factory() as session:
        with session.begin():
            extra_emails = {
                value.strip().lower()
                for value in os.getenv("CLEANUP_EXTRA_EMAILS", "").split(",")
                if value.strip()
            }
            users = [
                row
                for row in session.execute(text("SELECT id, email FROM users")).all()
                if str(row[1]).lower().endswith("@example.com")
                or str(row[1]).lower() in extra_emails
            ]
            if not users:
                print("No target accounts found.")
                return

            user_ids = [str(row[0]) for row in users]
            profile_ids = [
                str(row[0])
                for row in session.execute(
                    in_ids("SELECT id FROM seller_profiles WHERE user_id IN :ids"),
                    {"ids": user_ids},
                ).all()
            ]
            order_ids = [
                str(row[0])
                for row in session.execute(
                    in_ids("SELECT id FROM orders WHERE buyer_user_id IN :ids"),
                    {"ids": user_ids},
                ).all()
            ]

            if order_ids:
                session.execute(
                    in_ids("DELETE FROM order_items WHERE order_id IN :ids"),
                    {"ids": order_ids},
                )
                session.execute(
                    in_ids("DELETE FROM orders WHERE id IN :ids"), {"ids": order_ids}
                )
            if profile_ids:
                session.execute(
                    in_ids("DELETE FROM products WHERE seller_profile_id IN :ids"),
                    {"ids": profile_ids},
                )
                session.execute(
                    in_ids("DELETE FROM seller_profiles WHERE id IN :ids"),
                    {"ids": profile_ids},
                )
            session.execute(
                in_ids("DELETE FROM users WHERE id IN :ids"), {"ids": user_ids}
            )

        print(f"Removed {len(users)} test users:")
        for _, email in users:
            print(f"  {email}")
        print(f"Removed {len(profile_ids)} seller profiles and {len(order_ids)} orders.")


if __name__ == "__main__":
    main()
