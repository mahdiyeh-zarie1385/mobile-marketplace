"""Public catalog use cases: search/filter/paginate and read one product."""

from dataclasses import dataclass

from app.modules.catalog.domain.catalog_item import CatalogItem
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.errors import ProductNotFoundError
from app.modules.catalog.ports.product_repository import ProductRepository


@dataclass(frozen=True)
class CatalogResult:
    items: list[CatalogItem]
    total: int
    page: int
    page_size: int


class SearchCatalog:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(self, query: CatalogQuery) -> CatalogResult:
        return CatalogResult(
            items=self._repository.search_public(query),
            total=self._repository.count_public(query),
            page=query.page,
            page_size=query.page_size,
        )


class GetPublicProduct:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(self, product_id: object) -> CatalogItem:
        item = self._repository.get_public_by_id(product_id)
        if item is None:
            raise ProductNotFoundError("Product not found.")
        return item
