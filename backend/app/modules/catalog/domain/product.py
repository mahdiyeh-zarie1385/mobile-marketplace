"""Product aggregate owned by a seller profile."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from app.modules.catalog.domain.value_objects import (
    Category,
    Description,
    ImageUrls,
    Money,
    StockQuantity,
    Title,
)

ACTIVE_STATUS = "active"
ARCHIVED_STATUS = "archived"


@dataclass(slots=True)
class Product:
    id: object
    seller_profile_id: object
    title: str
    description: str
    price_minor_units: int
    currency: str
    stock_quantity: int
    category: str
    images: tuple[str, ...]
    status: str = ACTIVE_STATUS
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def create(
        cls,
        seller_profile_id: object,
        title: Title,
        description: Description,
        money: Money,
        stock: StockQuantity,
        category: Category,
        images: ImageUrls,
    ) -> "Product":
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            seller_profile_id=seller_profile_id,
            title=str(title),
            description=str(description),
            price_minor_units=money.amount_minor_units,
            currency=money.currency,
            stock_quantity=stock.value,
            category=str(category),
            images=images.values,
            status=ACTIVE_STATUS,
            created_at=now,
            updated_at=now,
        )

    def update_fields(
        self,
        title: Title,
        description: Description,
        money: Money,
        stock: StockQuantity,
        category: Category,
        images: ImageUrls,
    ) -> "Product":
        return Product(
            id=self.id,
            seller_profile_id=self.seller_profile_id,
            title=str(title),
            description=str(description),
            price_minor_units=money.amount_minor_units,
            currency=money.currency,
            stock_quantity=stock.value,
            category=str(category),
            images=images.values,
            status=self.status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )

    def archive(self) -> "Product":
        archived = Product(
            id=self.id,
            seller_profile_id=self.seller_profile_id,
            title=self.title,
            description=self.description,
            price_minor_units=self.price_minor_units,
            currency=self.currency,
            stock_quantity=self.stock_quantity,
            category=self.category,
            images=self.images,
            status=ARCHIVED_STATUS,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )
        return archived

    def api_view(self) -> dict[str, object]:
        return {
            "id": str(self.id),
            "seller_profile_id": str(self.seller_profile_id),
            "title": self.title,
            "description": self.description,
            "price": Money.from_minor_units(
                self.price_minor_units, self.currency
            ).display(),
            "price_minor_units": self.price_minor_units,
            "currency": self.currency,
            "stock_quantity": self.stock_quantity,
            "category": self.category,
            "images": list(self.images),
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
