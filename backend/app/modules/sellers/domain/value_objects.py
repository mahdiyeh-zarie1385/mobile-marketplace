"""Seller profile value objects and public slug generation."""

import re
from dataclasses import dataclass

from app.modules.sellers.domain.errors import SellerValidationError

MAX_NAME_LENGTH = 100
MAX_BIO_LENGTH = 1000
MAX_CONTACT_LENGTH = 200


def _bounded_text(value: str, field: str, minimum: int, maximum: int) -> str:
    if not isinstance(value, str):
        raise SellerValidationError(f"{field} must be text.")
    cleaned = value.strip()
    if len(cleaned) < minimum or len(cleaned) > maximum:
        raise SellerValidationError(
            f"{field} must be between {minimum} and {maximum} characters."
        )
    return cleaned


@dataclass(frozen=True)
class SellerName:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "value", _bounded_text(self.value, "Name", 2, MAX_NAME_LENGTH)
        )

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class ShopName:
    value: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "value", _bounded_text(self.value, "Shop name", 2, MAX_NAME_LENGTH)
        )

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Bio:
    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str) or len(self.value) > MAX_BIO_LENGTH:
            raise SellerValidationError(
                f"Bio must be at most {MAX_BIO_LENGTH} characters."
            )
        object.__setattr__(self, "value", self.value)

    def __str__(self) -> str:
        return self.value


class ContactInfo:
    """Seller-published contact details. Unknown keys are rejected."""

    FIELDS = ("email", "phone", "website")

    def __init__(
        self,
        email: str | None = None,
        phone: str | None = None,
        website: str | None = None,
        **kwargs: object,
    ) -> None:
        if kwargs:
            raise SellerValidationError("Unknown contact field.")
        self.email = self._clean("email", email)
        self.phone = self._clean("phone", phone)
        self.website = self._clean("website", website)
        if not any((self.email, self.phone, self.website)):
            raise SellerValidationError("At least one contact method is required.")

    @staticmethod
    def _clean(field: str, raw: str | None) -> str | None:
        if raw is None:
            return None
        return _bounded_text(raw, field, 1, MAX_CONTACT_LENGTH)

    def as_dict(self) -> dict[str, str | None]:
        return {field: getattr(self, field) for field in self.FIELDS}

    def provided(self) -> dict[str, str]:
        return {
            key: value
            for key, value in self.as_dict().items()
            if value is not None
        }


def generate_slug(shop_name: str) -> str:
    without_apostrophes = shop_name.replace("'", "").replace("\u2019", "")
    slug = re.sub(r"[^a-z0-9]+", "-", without_apostrophes.lower()).strip("-")
    if not slug:
        raise SellerValidationError("Shop name must contain alphanumeric characters.")
    return slug
