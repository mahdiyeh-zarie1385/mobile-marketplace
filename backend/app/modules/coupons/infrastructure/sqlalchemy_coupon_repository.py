"""SQLAlchemy coupon repository adapter."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.infrastructure.database import CouponModel
from app.modules.coupons.domain.coupon import Coupon
from app.modules.coupons.domain.errors import CouponValidationError
from app.modules.coupons.ports.coupon_repository import CouponRepository


def _to_domain(model: CouponModel) -> Coupon:
    return Coupon(
        id=UUID(model.id),
        code=model.code,
        discount_percentage=model.discount_percentage,
        is_active=bool(model.is_active),
        expiry_date=model.expiry_date,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyCouponRepository(CouponRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, coupon: Coupon) -> Coupon:
        model = CouponModel(
            id=str(coupon.id),
            code=coupon.code,
            discount_percentage=coupon.discount_percentage,
            is_active=coupon.is_active,
            expiry_date=coupon.expiry_date,
            created_at=coupon.created_at,
            updated_at=coupon.updated_at,
        )
        self._session.add(model)
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise CouponValidationError("Coupon code already exists.") from exc
        self._session.refresh(model)
        return _to_domain(model)

    def get_by_code(self, code: str) -> Coupon | None:
        model = (
            self._session.query(CouponModel)
            .filter(CouponModel.code == code.strip().upper())
            .first()
        )
        return _to_domain(model) if model else None

    def get_by_id(self, coupon_id: object) -> Coupon | None:
        model = self._session.get(CouponModel, str(coupon_id))
        return _to_domain(model) if model else None

    def list_all(self, limit: int, offset: int) -> list[Coupon]:
        models = (
            self._session.query(CouponModel)
            .order_by(CouponModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [_to_domain(model) for model in models]

    def count_all(self) -> int:
        return int(self._session.query(CouponModel).count())

    def save(self, coupon: Coupon) -> Coupon:
        model = self._session.get(CouponModel, str(coupon.id))
        if model is None:
            raise CouponValidationError("Coupon not found.")
        model.is_active = coupon.is_active
        model.updated_at = coupon.updated_at
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)
