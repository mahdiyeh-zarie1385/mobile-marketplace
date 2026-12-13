"""In-memory test doubles. Test-only code, not production implementation."""

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from app.modules.identity.domain.user import User


def make_user(
    email: str = "buyer@example.com",
    password_hash: str = "argon2id$stored$hash",
    roles: tuple[str, ...] = ("buyer",),
    status: str = "active",
    email_verified: bool = False,
    id: object | None = None,
) -> User:
    return User(
        id=id if id is not None else uuid4(),
        email=email,
        password_hash=password_hash,
        status=status,
        roles=roles,
        email_verified=email_verified,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )


class FakePasswordHasher:
    def __init__(
        self, hash_value: str = "hashed-password", valid_password: str | None = None
    ) -> None:
        self.hash_value = hash_value
        self.hashed_inputs: list[str] = []
        self.verified_inputs: list[tuple[str, str]] = []
        self._accepted: dict[str, str] = {}
        if valid_password is not None:
            self._accepted[valid_password] = hash_value

    def hash(self, raw_password: str) -> str:
        self.hashed_inputs.append(raw_password)
        self._accepted[raw_password] = self.hash_value
        return self.hash_value

    def verify(self, raw_password: str, password_hash: str) -> bool:
        self.verified_inputs.append((raw_password, password_hash))
        return self._accepted.get(raw_password) == password_hash


class FakeTokenService:
    def __init__(self) -> None:
        self.issued_for: list[User] = []

    def issue_access_token(self, user: User) -> str:
        self.issued_for.append(user)
        return "signed.jwt.token"

    def decode_access_token(self, token: str) -> dict[str, object]:
        if token != "signed.jwt.token":
            raise ValueError("invalid token")
        return {"sub": "user-id", "roles": ["buyer"]}


class FakeUserRepository:
    def __init__(self, users: list[User] | None = None) -> None:
        self._users: dict[str, User] = {}
        for user in users or []:
            self._users[user.email.lower()] = user
        self.added: list[User] = []

    def add(self, user: User) -> User:
        if user.email.lower() in self._users:
            from app.modules.identity.domain.errors import EmailAlreadyExistsError

            raise EmailAlreadyExistsError("Email is already registered.")
        self._users[user.email.lower()] = user
        self.added.append(user)
        return user

    def get_by_email(self, email: str) -> User | None:
        return self._users.get(email.strip().lower())

    def get_by_id(self, user_id: object) -> User | None:
        for user in self._users.values():
            if str(user.id) == str(user_id):
                return user
        return None

    def list_all(self, limit: int, offset: int) -> list[User]:
        return list(self._users.values())[offset : offset + limit]

    def count_all(self) -> int:
        return len(self._users)

    def grant_role(self, user_id: object, role: str) -> User | None:
        user = self.get_by_id(user_id)
        if user is None:
            return None
        if role not in user.roles:
            user.roles = tuple(list(user.roles) + [role])
        return user


class FakeRateLimiter:
    def __init__(self) -> None:
        self.checked: list[str] = []

    def check(self, key: str) -> None:
        self.checked.append(key)


def claims(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "sub": "11111111-1111-1111-1111-111111111111",
        "roles": ["buyer"],
        "email_verified": False,
        "iss": "marketplace",
        "aud": "marketplace-clients",
    }
    base.update(overrides)
    return base


def simple_user_response(user: User) -> SimpleNamespace:
    return SimpleNamespace(id=user.id, email=user.email, roles=user.roles)


class FakeSellerProfileStore:
    """In-memory seller persistence gateway with the same atomic contract as the DB adapter."""

    def __init__(self) -> None:
        self._by_user: dict[str, object] = {}
        self._by_slug: dict[str, object] = {}
        self.granted_seller_roles: list[str] = []

    def add(self, profile: object, grant_seller_role: bool = True) -> object:
        from app.modules.sellers.domain.errors import SellerProfileAlreadyExistsError

        user_key = str(profile.user_id)  # type: ignore[attr-defined]
        if user_key in self._by_user or profile.slug in self._by_slug:  # type: ignore[attr-defined]
            raise SellerProfileAlreadyExistsError("Seller profile already exists.")
        self._by_user[user_key] = profile
        self._by_slug[profile.slug] = profile  # type: ignore[attr-defined]
        if grant_seller_role:
            self.granted_seller_roles.append(user_key)
        return profile

    def slug_exists(self, slug: str) -> bool:
        return slug in self._by_slug

    def get_by_user_id(self, user_id: object) -> object | None:
        return self._by_user.get(str(user_id))

    def get_by_slug(self, slug: str) -> object | None:
        return self._by_slug.get(slug)

    def update(self, profile: object) -> object:
        user_key = str(profile.user_id)  # type: ignore[attr-defined]
        self._by_user[user_key] = profile
        self._by_slug[profile.slug] = profile  # type: ignore[attr-defined]
        return profile

    def get_by_id(self, profile_id: object) -> object | None:
        for profile in self._by_user.values():
            if str(profile.id) == str(profile_id):  # type: ignore[attr-defined]
                return profile
        return None

    def list_all(self, limit: int, offset: int) -> list[object]:
        return list(self._by_user.values())[offset : offset + limit]

    def count_all(self) -> int:
        return len(self._by_user)


class FakeCouponRepository:
    def __init__(self) -> None:
        self._items: dict[str, object] = {}

    def add(self, coupon: object) -> object:
        self._items[str(coupon.code)] = coupon  # type: ignore[attr-defined]
        return coupon

    def get_by_code(self, code: str) -> object | None:
        return self._items.get(code.strip().upper())

    def get_by_id(self, coupon_id: object) -> object | None:
        for coupon in self._items.values():
            if str(coupon.id) == str(coupon_id):  # type: ignore[attr-defined]
                return coupon
        return None

    def list_all(self, limit: int, offset: int) -> list[object]:
        return list(self._items.values())[offset : offset + limit]

    def count_all(self) -> int:
        return len(self._items)

    def save(self, coupon: object) -> object:
        self._items[str(coupon.code)] = coupon  # type: ignore[attr-defined]
        return coupon


class FakeAuditLogRepository:
    def __init__(self) -> None:
        self.entries: list[object] = []

    def add(self, entry: object) -> object:
        self.entries.append(entry)
        return entry

    def list_by_target(self, target_type: str, target_id: object) -> list[object]:
        return [
            entry
            for entry in self.entries
            if entry.target_type == target_type  # type: ignore[attr-defined]
            and str(entry.target_id) == str(target_id)  # type: ignore[attr-defined]
        ]


class FakeProductRepository:
    """In-memory product store scoped by seller profile id."""

    def __init__(self) -> None:
        self._products: dict[str, object] = {}
        self.seller_shop_names: dict[str, str] = {}
        self.published_seller_ids: set[str] = set()

    def add(self, product: object) -> object:
        self._products[str(product.id)] = product  # type: ignore[attr-defined]
        return product

    def get_by_id(self, product_id: object) -> object | None:
        return self._products.get(str(product_id))

    def get_by_id_for_seller(
        self, product_id: object, seller_profile_id: object
    ) -> object | None:
        product = self._products.get(str(product_id))
        if product is None or str(product.seller_profile_id) != str(seller_profile_id):  # type: ignore[attr-defined]
            return None
        if product.status == "archived":  # type: ignore[attr-defined]
            return None
        return product

    def list_active_by_seller(
        self, seller_profile_id: object, limit: int, offset: int
    ) -> list[object]:
        matches = [
            product
            for product in self._products.values()
            if str(product.seller_profile_id) == str(seller_profile_id)  # type: ignore[attr-defined]
            and product.status == "active"  # type: ignore[attr-defined]
        ]
        return matches[offset : offset + limit]

    def add_product_for_seller(
        self,
        seller_profile_id: object,
        title: str,
        description: str,
        price_minor_units: int,
        currency: str,
        category: str,
    ) -> object:
        from datetime import datetime, timedelta, timezone

        from app.modules.catalog.domain.product import Product

        created = datetime.now(timezone.utc) - timedelta(seconds=len(self._products))
        product = Product(
            id=uuid4(),
            seller_profile_id=seller_profile_id,
            title=title,
            description=description,
            price_minor_units=price_minor_units,
            currency=currency,
            stock_quantity=5,
            category=category,
            images=("https://cdn.example.com/a.jpg",),
            status="active",
            created_at=created,
            updated_at=created,
        )
        return self.add(product)

    def _public_items(self, query: object) -> list[object]:
        from app.modules.catalog.domain.catalog_item import CatalogItem

        term = getattr(query, "term", None)
        if term:
            term = term.replace(r"\%", "%").replace(r"\_", "_").lower()
        category = getattr(query, "category", None)
        currency = getattr(query, "currency", None)
        minimum = getattr(query, "min_price_minor_units", None)
        maximum = getattr(query, "max_price_minor_units", None)
        min_discount = getattr(query, "min_discount_percent", None)

        matches: list[object] = []
        for product in self._products.values():
            seller_key = str(product.seller_profile_id)  # type: ignore[attr-defined]
            if product.status != "active":  # type: ignore[attr-defined]
                continue
            if self.published_seller_ids and seller_key not in self.published_seller_ids:
                continue
            if term and term not in (
                product.title.lower() + " " + product.description.lower()  # type: ignore[attr-defined]
            ):
                continue
            if category and product.category.lower() != category:  # type: ignore[attr-defined]
                continue
            if currency and product.currency != currency:  # type: ignore[attr-defined]
                continue
            price = product.price_minor_units  # type: ignore[attr-defined]
            if min_discount is not None:
                from app.modules.catalog.domain.value_objects import discount_percent

                actual = discount_percent(
                    price,
                    getattr(product, "discount_price_minor_units", None),
                )
                if actual < min_discount:
                    continue
            if minimum is not None and price < minimum:
                continue
            if maximum is not None and price > maximum:
                continue
            matches.append(
                CatalogItem(
                    product=product,
                    shop_name=self.seller_shop_names.get(seller_key, "Seller"),
                )
            )
        matches.sort(key=lambda item: item.product.created_at, reverse=True)  # type: ignore[attr-defined]
        return matches

    def search_public(self, query: object) -> list[object]:
        items = self._public_items(query)
        offset = (getattr(query, "page", 1) - 1) * getattr(query, "page_size", 20)
        return items[offset : offset + getattr(query, "page_size", 20)]

    def count_public(self, query: object) -> int:
        return len(self._public_items(query))

    def get_public_by_id(self, product_id: object) -> object | None:
        from app.modules.catalog.domain.catalog_item import CatalogItem

        product = self._products.get(str(product_id))
        if product is None or product.status != "active":  # type: ignore[attr-defined]
            return None
        seller_key = str(product.seller_profile_id)  # type: ignore[attr-defined]
        if self.published_seller_ids and seller_key not in self.published_seller_ids:
            return None
        return CatalogItem(
            product=product,
            shop_name=self.seller_shop_names.get(seller_key, "Seller"),
        )

    def count_active_by_seller(self, seller_profile_id: object) -> int:
        return len(self.list_active_by_seller(seller_profile_id, 1000, 0))

    def list_all(self, limit: int, offset: int) -> list[object]:
        return list(self._products.values())[offset : offset + limit]

    def count_all(self) -> int:
        return len(self._products)

    def update(self, product: object) -> object:
        self._products[str(product.id)] = product  # type: ignore[attr-defined]
        return product

    def archive(self, product: object) -> object:
        self._products[str(product.id)] = product  # type: ignore[attr-defined]
        return product
