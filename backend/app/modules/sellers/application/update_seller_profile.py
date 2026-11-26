"""Update only the authenticated owner's editable profile fields."""

from app.modules.sellers.domain.errors import SellerProfileNotFoundError
from app.modules.sellers.domain.seller_profile import SellerProfile
from app.modules.sellers.domain.value_objects import (
    Bio,
    ContactInfo,
    SellerName,
    ShopName,
)
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


class UpdateSellerProfile:
    def __init__(self, store: SellerProfileStore) -> None:
        self._store = store

    def execute(
        self,
        user_id: object,
        name: str,
        shop_name: str,
        bio: str,
        contact_info: dict[str, str],
    ) -> SellerProfile:
        existing = self._store.get_by_user_id(user_id)
        if existing is None:
            raise SellerProfileNotFoundError("Seller profile not found.")

        updated = existing.update_fields(
            name=SellerName(name),
            shop_name=ShopName(shop_name),
            bio=Bio(bio),
            contact_info=ContactInfo(**contact_info),
        )
        return self._store.update(updated)
