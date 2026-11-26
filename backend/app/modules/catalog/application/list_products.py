"""List the authenticated seller's active products with pagination."""

from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository


class ListProducts:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(
        self, seller_profile_id: object, page: int = 1, page_size: int = 20
    ) -> list[Product]:
        safe_page = max(1, page)
        safe_size = min(max(1, page_size), 100)
        offset = (safe_page - 1) * safe_size
        return self._repository.list_active_by_seller(
            seller_profile_id, safe_size, offset
        )
