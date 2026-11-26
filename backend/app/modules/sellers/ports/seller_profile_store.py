"""Persistence gateway for seller profiles and the atomic seller-role grant."""

from typing import Protocol, runtime_checkable

from app.modules.sellers.domain.seller_profile import SellerProfile


@runtime_checkable
class SellerProfileStore(Protocol):
    def add(
        self, profile: SellerProfile, grant_seller_role: bool = True
    ) -> SellerProfile: ...

    def slug_exists(self, slug: str) -> bool: ...

    def get_by_user_id(self, user_id: object) -> SellerProfile | None: ...

    def get_by_slug(self, slug: str) -> SellerProfile | None: ...

    def update(self, profile: SellerProfile) -> SellerProfile: ...
