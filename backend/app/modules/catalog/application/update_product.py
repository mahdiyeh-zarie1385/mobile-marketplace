"""Update only the seller's own active product."""

from app.modules.catalog.domain.errors import (
    ProductForbiddenError,
    ProductNotFoundError,
)
from app.modules.catalog.domain.product import Product
from app.modules.catalog.domain.value_objects import (
    Category,
    Description,
    ImageUrls,
    Money,
    StockQuantity,
    Title,
)
from app.modules.catalog.ports.product_repository import ProductRepository


class UpdateProduct:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(
        self,
        seller_profile_id: object,
        product_id: object,
        title: str,
        description: str,
        price: str,
        currency: str,
        stock_quantity: int,
        category: str,
        images: list[str],
    ) -> Product:
        existing = self._repository.get_by_id_for_seller(product_id, seller_profile_id)
        if existing is None:
            stored = self._repository.get_by_id(product_id)
            if stored is None or stored.status == "archived":
                raise ProductNotFoundError("Product not found.")
            raise ProductForbiddenError("You cannot edit another seller's product.")

        updated = existing.update_fields(
            title=Title(title),
            description=Description(description),
            money=Money.from_decimal_string(price, currency),
            stock=StockQuantity(stock_quantity),
            category=Category(category),
            images=ImageUrls(images),
        )
        return self._repository.update(updated)
