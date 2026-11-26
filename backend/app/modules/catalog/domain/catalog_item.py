"""Public catalog projection: a product plus its seller's shop name."""

from dataclasses import dataclass

from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import Money


@dataclass(frozen=True)
class CatalogItem:
    product: Product
    shop_name: str

    def api_view(self) -> dict[str, object]:
        return {
            "id": str(self.product.id),
            "title": self.product.title,
            "description": self.product.description,
            "price": Money.from_minor_units(
                self.product.price_minor_units, self.product.currency
            ).display(),
            "currency": self.product.currency,
            "stock_quantity": self.product.stock_quantity,
            "category": self.product.category,
            "images": list(self.product.images),
            "shop_name": self.shop_name,
            "created_at": self.product.created_at.isoformat(),
        }
