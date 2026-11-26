"""Read own or public seller profile projections."""

from app.modules.sellers.domain.errors import SellerProfileNotFoundError
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


class GetSellerProfile:
    def __init__(self, store: SellerProfileStore) -> None:
        self._store = store

    def by_slug(self, slug: str) -> dict[str, object]:
        profile = self._store.get_by_slug(slug)
        if profile is None:
            raise SellerProfileNotFoundError("Seller profile not found.")
        return profile.public_view()

    def by_user_id(self, user_id: object) -> dict[str, object]:
        profile = self._store.get_by_user_id(user_id)
        if profile is None:
            raise SellerProfileNotFoundError("Seller profile not found.")
        return profile.own_view()
