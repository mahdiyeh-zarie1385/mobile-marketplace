"""Seller profile HTTP API: HTTP concerns only, no business rules."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user, get_seller_profile_store
from app.api.v1.schemas import (
    PublicSellerProfileResponse,
    SellerProfileCreateRequest,
    SellerProfileResponse,
)
from app.modules.identity.domain.user import User
from app.modules.sellers.application.create_seller_profile import CreateSellerProfile
from app.modules.sellers.application.get_seller_profile import GetSellerProfile
from app.modules.sellers.application.update_seller_profile import UpdateSellerProfile
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore

router = APIRouter(prefix="/api/v1/sellers", tags=["sellers"])


@router.post("/me", response_model=SellerProfileResponse, status_code=201)
def create_my_profile(
    payload: SellerProfileCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
) -> SellerProfileResponse:
    profile = CreateSellerProfile(store).execute(
        user_id=current_user.id,
        name=payload.name,
        shop_name=payload.shop_name,
        bio=payload.bio,
        contact_info=payload.contact_info.model_dump(exclude_none=True),
    )
    return SellerProfileResponse(**profile.own_view())


@router.get("/me", response_model=SellerProfileResponse)
def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
) -> SellerProfileResponse:
    return SellerProfileResponse(
        **GetSellerProfile(store).by_user_id(current_user.id)
    )


@router.put("/me", response_model=SellerProfileResponse)
def update_my_profile(
    payload: SellerProfileCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
) -> SellerProfileResponse:
    profile = UpdateSellerProfile(store).execute(
        user_id=current_user.id,
        name=payload.name,
        shop_name=payload.shop_name,
        bio=payload.bio,
        contact_info=payload.contact_info.model_dump(exclude_none=True),
    )
    return SellerProfileResponse(**profile.own_view())


@router.get("/{slug}", response_model=PublicSellerProfileResponse)
def get_public_profile(
    slug: str,
    store: Annotated[SellerProfileStore, Depends(get_seller_profile_store)],
) -> PublicSellerProfileResponse:
    return PublicSellerProfileResponse(
        **GetSellerProfile(store).by_slug(slug)
    )
