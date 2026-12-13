"""Admin-only HTTP endpoints. All authorization is enforced by require_admin."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response

from app.api.dependencies import (
    get_audit_log_repository,
    get_coupon_repository,
    get_product_repository,
    get_seller_profile_store,
    get_user_repository,
    require_admin,
)
from app.api.v1.schemas import (
    AdminCouponCreateRequest,
    AdminCouponListResponse,
    AdminCouponResponse,
    AdminProductListResponse,
    AdminProductResponse,
    AdminRejectRequest,
    AdminSellerListResponse,
    AdminSellerResponse,
    AdminUserListResponse,
    AdminUserResponse,
)
from app.modules.admin.application.admin_remove_product import AdminRemoveProduct
from app.modules.coupons.application.manage_coupons import (
    CreateCoupon,
    DeactivateCoupon,
    ListCoupons,
)
from app.modules.coupons.ports.coupon_repository import CouponRepository
from app.modules.admin.application.list_admin_records import (
    ListProducts,
    ListSellers,
    ListUsers,
)
from app.modules.admin.application.set_seller_status import SetSellerStatus
from app.modules.admin.ports.audit_log_repository import AuditLogRepository
from app.modules.catalog.ports.product_repository import ProductRepository
from app.modules.identity.domain.user import User
from app.modules.sellers.domain.seller_profile import PUBLISHED_STATUS, REJECTED_STATUS
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/users", response_model=AdminUserListResponse)
def list_users(
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[object, Depends(get_user_repository)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AdminUserListResponse:
    result = ListUsers(repository).execute(page, page_size)  # type: ignore[arg-type]
    return AdminUserListResponse(
        items=[AdminUserResponse(**user.public_view()) for user in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/sellers", response_model=AdminSellerListResponse)
def list_sellers(
    admin: Annotated[User, Depends(require_admin)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AdminSellerListResponse:
    result = ListSellers(store).execute(page, page_size)
    return AdminSellerListResponse(
        items=[AdminSellerResponse(**seller.own_view()) for seller in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/products", response_model=AdminProductListResponse)
def list_products(
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> AdminProductListResponse:
    result = ListProducts(repository).execute(page, page_size)
    return AdminProductListResponse(
        items=[AdminProductResponse(**product.api_view()) for product in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
    )


@router.post("/sellers/{seller_id}/approve", response_model=AdminSellerResponse)
def approve_seller(
    seller_id: UUID,
    admin: Annotated[User, Depends(require_admin)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
    audit: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> AdminSellerResponse:
    profile = SetSellerStatus(store, audit).execute(
        admin.id, seller_id, PUBLISHED_STATUS
    )
    return AdminSellerResponse(**profile.own_view())


@router.post("/sellers/{seller_id}/reject", response_model=AdminSellerResponse)
def reject_seller(
    seller_id: UUID,
    payload: AdminRejectRequest,
    admin: Annotated[User, Depends(require_admin)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
    audit: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> AdminSellerResponse:
    profile = SetSellerStatus(store, audit).execute(
        admin.id, seller_id, REJECTED_STATUS, payload.reason
    )
    return AdminSellerResponse(**profile.own_view())


@router.delete("/products/{product_id}", status_code=204)
def remove_product(
    product_id: UUID,
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
    audit: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
    reason: str = Query(default="Administrative moderation", max_length=500),
) -> Response:
    AdminRemoveProduct(repository, audit).execute(admin.id, product_id, reason)
    return Response(status_code=204)


@router.get("/coupons", response_model=AdminCouponListResponse)
def list_coupons(
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[CouponRepository, Depends(get_coupon_repository)],
) -> AdminCouponListResponse:
    result = ListCoupons(repository).execute()
    return AdminCouponListResponse(
        items=[AdminCouponResponse(**coupon.api_view()) for coupon in result.items],
        total=result.total,
    )


@router.post("/coupons", response_model=AdminCouponResponse, status_code=201)
def create_coupon(
    payload: AdminCouponCreateRequest,
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[CouponRepository, Depends(get_coupon_repository)],
    audit: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> AdminCouponResponse:
    coupon = CreateCoupon(repository, audit).execute(
        admin.id, payload.code, payload.discount_percentage, payload.expiry_date
    )
    return AdminCouponResponse(**coupon.api_view())


@router.post("/coupons/{coupon_id}/deactivate", response_model=AdminCouponResponse)
def deactivate_coupon(
    coupon_id: UUID,
    admin: Annotated[User, Depends(require_admin)],
    repository: Annotated[CouponRepository, Depends(get_coupon_repository)],
    audit: Annotated[AuditLogRepository, Depends(get_audit_log_repository)],
) -> AdminCouponResponse:
    coupon = DeactivateCoupon(repository, audit).execute(admin.id, coupon_id)
    return AdminCouponResponse(**coupon.api_view())
