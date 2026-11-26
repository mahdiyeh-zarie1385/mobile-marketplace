"""Create one seller profile and grant the seller role atomically."""

from app.modules.sellers.domain.seller_profile import SellerProfile
from app.modules.sellers.domain.value_objects import (
    Bio,
    ContactInfo,
    SellerName,
    ShopName,
    generate_slug,
)
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


class CreateSellerProfile:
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
        validated_name = SellerName(name)
        validated_shop_name = ShopName(shop_name)
        validated_bio = Bio(bio)
        validated_contact = ContactInfo(**contact_info)

        base_slug = generate_slug(str(validated_shop_name))
        slug = base_slug
        suffix = 2
        while self._store.slug_exists(slug):
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        profile = SellerProfile.create(
            user_id=user_id,
            name=validated_name,
            shop_name=validated_shop_name,
            slug=slug,
            bio=validated_bio,
            contact_info=validated_contact,
        )
        return self._store.add(profile, grant_seller_role=True)
