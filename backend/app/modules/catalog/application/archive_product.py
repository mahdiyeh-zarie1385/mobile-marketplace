"""Soft-archive a product owned by the authenticated seller profile."""

from app.modules.catalog.domain.errors import (
    ProductForbiddenError,
    ProductNotFoundError,
)
from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository


class ArchiveProduct:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(self, seller_profile_id: object, product_id: object) -> Product:
        existing = self._repository.get_by_id_for_seller(product_id, seller_profile_id)
        if existing is None:
            stored = self._repository.get_by_id(product_id)
            if stored is None or stored.status == "archived":
                raise ProductNotFoundError("Product not found.")
            raise ProductForbiddenError("You cannot archive another seller's product.")
        return self._repository.archive(existing.archive())
