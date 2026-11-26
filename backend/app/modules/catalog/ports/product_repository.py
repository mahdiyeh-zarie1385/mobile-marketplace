"""Port for product persistence, scoped by seller profile."""

from typing import Protocol, runtime_checkable

from app.modules.catalog.domain.catalog_item import CatalogItem
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.product import Product


@runtime_checkable
class ProductRepository(Protocol):
    def add(self, product: Product) -> Product: ...

    def get_by_id(self, product_id: object) -> Product | None: ...

    def get_by_id_for_seller(
        self, product_id: object, seller_profile_id: object
    ) -> Product | None: ...

    def list_active_by_seller(
        self, seller_profile_id: object, limit: int, offset: int
    ) -> list[Product]: ...

    def count_active_by_seller(self, seller_profile_id: object) -> int: ...

    def search_public(self, query: CatalogQuery) -> list[CatalogItem]: ...

    def count_public(self, query: CatalogQuery) -> int: ...

    def get_public_by_id(self, product_id: object) -> CatalogItem | None: ...

    def update(self, product: Product) -> Product: ...

    def archive(self, product: Product) -> Product: ...
