"""Cart endpoints. Cart state is client-side; totals are computed server-side."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_coupon_repository, get_current_user
from app.api.v1.schemas import (
    ApplyCouponRequest,
    ApplyCouponResponse,
)
from app.modules.coupons.application.apply_coupon import ApplyCoupon
from app.modules.coupons.ports.coupon_repository import CouponRepository
from app.modules.identity.domain.user import User

router = APIRouter(prefix="/api/v1/cart", tags=["cart"])


@router.post("/apply-coupon", response_model=ApplyCouponResponse)
def apply_coupon(
    payload: ApplyCouponRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    repository: Annotated[CouponRepository, Depends(get_coupon_repository)],
) -> ApplyCouponResponse:
    result = ApplyCoupon(repository).execute(
        payload.code,
        [item.model_dump() for item in payload.items],
    )
    return ApplyCouponResponse(
        original_total=result.original_total,
        discount_amount=result.discount_amount,
        final_total=result.final_total,
        currency=result.currency,
        coupon_code=result.coupon_code,
    )
