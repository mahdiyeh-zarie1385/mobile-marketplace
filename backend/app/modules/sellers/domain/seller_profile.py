"""Seller profile aggregate. Slug and owner are immutable after creation."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.modules.sellers.domain.value_objects import (
    Bio,
    ContactInfo,
    SellerName,
    ShopName,
)

PENDING_STATUS = "pending"
PUBLISHED_STATUS = "published"
REJECTED_STATUS = "rejected"


@dataclass(slots=True)
class SellerProfile:
    id: object
    user_id: object
    name: str
    shop_name: str
    slug: str
    bio: str
    contact_info: dict[str, str]
    status: str = PENDING_STATUS
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def create(
        cls,
        user_id: object,
        name: SellerName,
        shop_name: ShopName,
        slug: str,
        bio: Bio,
        contact_info: ContactInfo,
    ) -> "SellerProfile":
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            user_id=user_id,
            name=str(name),
            shop_name=str(shop_name),
            slug=slug,
            bio=str(bio),
            contact_info=contact_info.provided(),
            status=PENDING_STATUS,
            created_at=now,
            updated_at=now,
        )

    def update_fields(
        self,
        name: SellerName,
        shop_name: ShopName,
        bio: Bio,
        contact_info: ContactInfo,
    ) -> "SellerProfile":
        return SellerProfile(
            id=self.id,
            user_id=self.user_id,
            name=str(name),
            shop_name=str(shop_name),
            slug=self.slug,
            bio=str(bio),
            contact_info=contact_info.provided(),
            status=self.status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )

    def _with_status(self, status: str) -> "SellerProfile":
        return SellerProfile(
            id=self.id,
            user_id=self.user_id,
            name=self.name,
            shop_name=self.shop_name,
            slug=self.slug,
            bio=self.bio,
            contact_info=dict(self.contact_info),
            status=status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )

    def approve(self) -> "SellerProfile":
        return self._with_status(PUBLISHED_STATUS)

    def reject(self) -> "SellerProfile":
        return self._with_status(REJECTED_STATUS)

    def public_view(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "name": self.name,
            "shop_name": self.shop_name,
            "slug": self.slug,
            "bio": self.bio,
            "contact_info": dict(self.contact_info),
            "created_at": self.created_at.isoformat(),
        }

    def own_view(self) -> dict[str, object]:
        view = self.public_view()
        view["user_id"] = str(self.user_id)
        view["status"] = self.status
        view["updated_at"] = self.updated_at.isoformat()
        return view
