"""Admin listing use cases with bounded pagination."""

from dataclasses import dataclass
from typing import Generic, TypeVar

from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository
from app.modules.identity.domain.user import User
from app.modules.identity.ports.user_repository import UserRepository
from app.modules.sellers.domain.seller_profile import SellerProfile
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore

T = TypeVar("T")


@dataclass(frozen=True)
class AdminPage(Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int


def _bounds(page: int, page_size: int) -> tuple[int, int]:
    safe_page = max(1, page)
    safe_size = min(max(1, page_size), 100)
    return safe_size, (safe_page - 1) * safe_size


class ListUsers:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def execute(self, page: int = 1, page_size: int = 20) -> AdminPage[User]:
        size, offset = _bounds(page, page_size)
        return AdminPage(
            items=self._repository.list_all(size, offset),
            total=self._repository.count_all(),
            page=page,
            page_size=page_size,
        )


class ListSellers:
    def __init__(self, store: SellerProfileStore) -> None:
        self._store = store

    def execute(self, page: int = 1, page_size: int = 20) -> AdminPage[SellerProfile]:
        size, offset = _bounds(page, page_size)
        return AdminPage(
            items=self._store.list_all(size, offset),
            total=self._store.count_all(),
            page=page,
            page_size=page_size,
        )


class ListProducts:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def execute(self, page: int = 1, page_size: int = 20) -> AdminPage[Product]:
        size, offset = _bounds(page, page_size)
        return AdminPage(
            items=self._repository.list_all(size, offset),
            total=self._repository.count_all(),
            page=page,
            page_size=page_size,
        )
