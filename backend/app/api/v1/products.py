"""Product management HTTP API. Business rules live in the catalog module."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response

from app.api.dependencies import (
    get_current_seller_profile,
    get_product_repository,
)
from app.api.v1.schemas import (
    ProductCreateRequest,
    ProductListResponse,
    ProductResponse,
)
from app.modules.catalog.application.archive_product import ArchiveProduct
from app.modules.catalog.application.create_product import CreateProduct
from app.modules.catalog.application.get_product import GetProduct
from app.modules.catalog.application.list_products import ListProducts
from app.modules.catalog.application.update_product import UpdateProduct
from app.modules.catalog.ports.product_repository import ProductRepository

router = APIRouter(tags=["products"])


def _seller_id(profile: dict[str, object]) -> object:
    return profile["id"]


@router.post("/api/v1/products", response_model=ProductResponse, status_code=201)
def create_product(
    payload: ProductCreateRequest,
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> ProductResponse:
    product = CreateProduct(repository).execute(
        seller_profile_id=_seller_id(seller_profile),
        title=payload.title,
        description=payload.description,
        price=payload.price,
        currency=payload.currency,
        stock_quantity=payload.stock_quantity,
        category=payload.category,
        images=payload.images,
        discount_price=payload.discount_price,
        discount_currency=payload.discount_currency,
    )
    return ProductResponse(**product.api_view())


@router.get(
    "/api/v1/sellers/me/products", response_model=ProductListResponse
)
def list_my_products(
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> ProductListResponse:
    seller_id = _seller_id(seller_profile)
    products = ListProducts(repository).execute(seller_id, page, page_size)
    return ProductListResponse(
        items=[ProductResponse(**product.api_view()) for product in products],
        total=repository.count_active_by_seller(seller_id),
        page=page,
        page_size=page_size,
    )


@router.get("/api/v1/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: UUID,
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> ProductResponse:
    product = GetProduct(repository).execute(_seller_id(seller_profile), product_id)
    return ProductResponse(**product.api_view())


@router.put("/api/v1/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID,
    payload: ProductCreateRequest,
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> ProductResponse:
    product = UpdateProduct(repository).execute(
        seller_profile_id=_seller_id(seller_profile),
        product_id=product_id,
        title=payload.title,
        description=payload.description,
        price=payload.price,
        currency=payload.currency,
        stock_quantity=payload.stock_quantity,
        category=payload.category,
        images=payload.images,
        discount_price=payload.discount_price,
        discount_currency=payload.discount_currency,
    )
    return ProductResponse(**product.api_view())


@router.delete("/api/v1/products/{product_id}", status_code=204)
def archive_product(
    product_id: UUID,
    seller_profile: Annotated[dict[str, object], Depends(get_current_seller_profile)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> Response:
    ArchiveProduct(repository).execute(_seller_id(seller_profile), product_id)
    return Response(status_code=204)
