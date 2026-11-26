"""Read one own active product."""

from app.modules.catalog.domain.errors import (
    ProductForbiddenError,
    ProductNotFoundError,
)
from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository


class GetProduct:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(self, seller_profile_id: object, product_id: object) -> Product:
        product = self._repository.get_by_id_for_seller(product_id, seller_profile_id)
        if product is None:
            existing = self._repository.get_by_id(product_id)
            if existing is None or existing.status == "archived":
                raise ProductNotFoundError("Product not found.")
            raise ProductForbiddenError("You cannot read another seller's product.")
        return product
