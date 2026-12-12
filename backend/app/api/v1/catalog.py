"""Public, read-only product catalog HTTP endpoints."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_product_repository
from app.api.v1.schemas import CatalogProductListResponse, CatalogProductResponse
from app.modules.catalog.application.search_catalog import (
    GetPublicProduct,
    SearchCatalog,
)
from app.modules.catalog.domain.catalog_query import CatalogQuery
from app.modules.catalog.domain.catalog_item import CatalogItem
from app.modules.catalog.ports.product_repository import ProductRepository

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])


@router.get("/products", response_model=CatalogProductListResponse)
def list_products(
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
    q: str | None = None,
    category: str | None = None,
    min_price: str | None = None,
    max_price: str | None = None,
    currency: str | None = None,
    min_discount_percent: int | None = Query(default=None, ge=0, le=100),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> CatalogProductListResponse:
    query = CatalogQuery.from_params(
        q=q,
        category=category,
        min_price=min_price,
        max_price=max_price,
        currency=currency,
        min_discount_percent=min_discount_percent,
        page=page,
        page_size=page_size,
    )
    result = SearchCatalog(repository).execute(query)
    return CatalogProductListResponse(
        items=[CatalogProductResponse(**item.api_view()) for item in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/products/{product_id}", response_model=CatalogProductResponse)
def get_product(
    product_id: UUID,
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> CatalogProductResponse:
    item = GetPublicProduct(repository).execute(product_id)
    return CatalogProductResponse(**item.api_view())
