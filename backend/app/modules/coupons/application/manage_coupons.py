"""Admin use cases for coupon management."""

from dataclasses import dataclass
from uuid import uuid4

from app.modules.admin.domain.audit import AuditLog
from app.modules.admin.domain.errors import AdminNotFoundError
from app.modules.admin.ports.audit_log_repository import AuditLogRepository
from app.modules.coupons.domain.coupon import Coupon, create_coupon
from app.modules.coupons.ports.coupon_repository import CouponRepository


@dataclass(frozen=True)
class CouponPage:
    items: list[Coupon]
    total: int


class CreateCoupon:
    def __init__(
        self, repository: CouponRepository, audit_repository: AuditLogRepository
    ) -> None:
        self._repository = repository
        self._audit = audit_repository

    def execute(
        self, admin_user_id: object, code: str, discount_percentage: int, expiry: str
    ) -> Coupon:
        coupon = create_coupon(code, discount_percentage, expiry)
        saved = self._repository.add(coupon)
        self._audit.add(
            AuditLog(
                id=uuid4(),
                actor_user_id=admin_user_id,
                action="coupon_created",
                target_type="coupon",
                target_id=saved.id,
                reason=f"{saved.code}: {saved.discount_percentage}%",
            )
        )
        return saved


class ListCoupons:
    def __init__(self, repository: CouponRepository) -> None:
        self._repository = repository

    def execute(self, limit: int = 100, offset: int = 0) -> CouponPage:
        return CouponPage(
            items=self._repository.list_all(limit, offset),
            total=self._repository.count_all(),
        )


class DeactivateCoupon:
    def __init__(
        self, repository: CouponRepository, audit_repository: AuditLogRepository
    ) -> None:
        self._repository = repository
        self._audit = audit_repository

    def execute(self, admin_user_id: object, coupon_id: object) -> Coupon:
        coupon = self._repository.get_by_id(coupon_id)
        if coupon is None:
            raise AdminNotFoundError("Coupon not found.")
        updated = self._repository.save(coupon.deactivate())
        self._audit.add(
            AuditLog(
                id=uuid4(),
                actor_user_id=admin_user_id,
                action="coupon_deactivated",
                target_type="coupon",
                target_id=coupon_id,
            )
        )
        return updated
