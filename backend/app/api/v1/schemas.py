"""Pydantic request/response schemas. ORM objects are never returned directly."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class RegisterRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    roles: list[str]
    email_verified: bool
    status: str
    created_at: datetime


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserResponse


class ContactInfoSchema(BaseModel):
    email: str | None = None
    phone: str | None = None
    website: str | None = None


class SellerProfileCreateRequest(BaseModel):
    name: str
    shop_name: str
    bio: str = ""
    contact_info: ContactInfoSchema


class SellerProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    shop_name: str
    slug: str
    bio: str
    contact_info: dict[str, str]
    status: str
    created_at: datetime
    updated_at: datetime


class PublicSellerProfileResponse(BaseModel):
    id: UUID
    name: str
    shop_name: str
    slug: str
    bio: str
    contact_info: dict[str, str]
    created_at: datetime


class ProductCreateRequest(BaseModel):
    title: str
    description: str = ""
    price: str
    currency: str
    stock_quantity: int
    category: str
    images: list[str] = []
    discount_price: str | None = None
    discount_currency: str | None = None


class ProductResponse(BaseModel):
    id: UUID
    seller_profile_id: UUID
    title: str
    description: str
    price: str
    price_minor_units: int
    currency: str
    discount_price: str | None = None
    discount_currency: str | None = None
    discount_percent: int = 0
    stock_quantity: int
    category: str
    images: list[str]
    status: str
    created_at: datetime
    updated_at: datetime


class ProductListResponse(BaseModel):
    items: list[ProductResponse]
    total: int
    page: int
    page_size: int


class CatalogProductResponse(BaseModel):
    id: UUID
    title: str
    description: str
    price: str
    currency: str
    discount_price: str | None = None
    discount_currency: str | None = None
    discount_percent: int = 0
    stock_quantity: int
    category: str
    images: list[str]
    shop_name: str
    created_at: datetime


class CatalogProductListResponse(BaseModel):
    items: list[CatalogProductResponse]
    total: int
    page: int
    page_size: int


class AiChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)

    @field_validator("question")
    @classmethod
    def non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Question cannot be blank.")
        return stripped


class AiChatResponse(BaseModel):
    answer: str
    ai_mode: str


class AiDescriptionRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)


class AiDescriptionResponse(BaseModel):
    description: str
    ai_mode: str


class AdminUserResponse(BaseModel):
    id: UUID
    email: str
    roles: list[str]
    status: str
    email_verified: bool
    created_at: datetime


class AdminSellerResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    shop_name: str
    slug: str
    bio: str
    contact_info: dict[str, str]
    status: str
    created_at: datetime


class AdminProductResponse(BaseModel):
    id: UUID
    seller_profile_id: UUID
    title: str
    description: str
    price: str
    price_minor_units: int
    currency: str
    stock_quantity: int
    category: str
    images: list[str]
    status: str
    created_at: datetime


class AdminRejectRequest(BaseModel):
    reason: str = Field(min_length=1, max_length=500)


class AdminUserListResponse(BaseModel):
    items: list[AdminUserResponse]
    total: int
    page: int
    page_size: int


class AdminSellerListResponse(BaseModel):
    items: list[AdminSellerResponse]
    total: int
    page: int
    page_size: int


class AdminProductListResponse(BaseModel):
    items: list[AdminProductResponse]
    total: int
    page: int
    page_size: int
