"""SQLAlchemy seller profile store; profile creation and role grant share one transaction."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import SellerProfileModel, UserModel
from app.modules.sellers.domain.errors import SellerProfileAlreadyExistsError
from app.modules.sellers.domain.seller_profile import SellerProfile
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


def _to_domain(model: SellerProfileModel) -> SellerProfile:
    return SellerProfile(
        id=UUID(model.id),
        user_id=UUID(model.user_id),
        name=model.name,
        shop_name=model.shop_name,
        slug=model.slug,
        bio=model.bio,
        contact_info=dict(model.contact_info),
        status=model.status,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemySellerProfileStore(SellerProfileStore):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(
        self, profile: SellerProfile, grant_seller_role: bool = True
    ) -> SellerProfile:
        model = SellerProfileModel(
            id=str(profile.id),
            user_id=str(profile.user_id),
            name=profile.name,
            shop_name=profile.shop_name,
            slug=profile.slug,
            bio=profile.bio,
            contact_info=dict(profile.contact_info),
            status=profile.status,
            created_at=profile.created_at,
            updated_at=profile.updated_at,
        )
        self._session.add(model)
        if grant_seller_role:
            user = self._session.get(UserModel, str(profile.user_id))
            if user is None:
                raise SellerProfileAlreadyExistsError("Owning user does not exist.")
            roles = list(user.roles)
            if "seller" not in roles:
                roles.append("seller")
                user.roles = roles
                user.updated_at = datetime.now(timezone.utc)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise SellerProfileAlreadyExistsError(
                "Seller profile already exists for this user or slug."
            ) from exc
        self._session.refresh(model)
        return _to_domain(model)

    def slug_exists(self, slug: str) -> bool:
        return (
            self._session.query(SellerProfileModel)
            .filter(SellerProfileModel.slug == slug)
            .first()
            is not None
        )

    def get_by_user_id(self, user_id: object) -> SellerProfile | None:
        model = (
            self._session.query(SellerProfileModel)
            .filter(SellerProfileModel.user_id == str(user_id))
            .first()
        )
        return _to_domain(model) if model else None

    def get_by_slug(self, slug: str) -> SellerProfile | None:
        model = (
            self._session.query(SellerProfileModel)
            .filter(SellerProfileModel.slug == slug)
            .first()
        )
        return _to_domain(model) if model else None

    def get_by_id(self, profile_id: object) -> SellerProfile | None:
        model = self._session.get(SellerProfileModel, str(profile_id))
        return _to_domain(model) if model else None

    def list_all(self, limit: int, offset: int) -> list[SellerProfile]:
        models = (
            self._session.query(SellerProfileModel)
            .order_by(SellerProfileModel.created_at)
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_all(self) -> int:
        return int(self._session.query(SellerProfileModel).count())

    def update(self, profile: SellerProfile) -> SellerProfile:
        model = self._session.get(SellerProfileModel, str(profile.id))
        if model is None:
            raise SellerProfileAlreadyExistsError("Seller profile does not exist.")
        model.name = profile.name
        model.shop_name = profile.shop_name
        model.bio = profile.bio
        model.contact_info = dict(profile.contact_info)
        model.updated_at = datetime.now(timezone.utc)
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)
