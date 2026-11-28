"""Approve or reject a seller profile and record an audit entry."""

from uuid import uuid4

from app.modules.admin.domain.audit import AuditLog
from app.modules.admin.domain.errors import AdminNotFoundError
from app.modules.admin.ports.audit_log_repository import AuditLogRepository
from app.modules.sellers.domain.seller_profile import (
    PUBLISHED_STATUS,
    REJECTED_STATUS,
    SellerProfile,
)
from app.modules.sellers.ports.seller_profile_store import SellerProfileStore


class SetSellerStatus:
    def __init__(
        self, store: SellerProfileStore, audit_repository: AuditLogRepository
    ) -> None:
        self._store = store
        self._audit = audit_repository

    def execute(
        self,
        actor_user_id: object,
        seller_id: object,
        target_status: str,
        reason: str = "",
    ) -> SellerProfile:
        profile = self._store.get_by_id(seller_id)
        if profile is None:
            raise AdminNotFoundError("Seller profile not found.")
        if profile.status == target_status:
            return profile  # idempotent: no duplicate audit entry

        if target_status == PUBLISHED_STATUS:
            updated = profile.approve()
            action = "seller_approved"
        elif target_status == REJECTED_STATUS:
            updated = profile.reject()
            action = "seller_rejected"
        else:
            raise AdminNotFoundError("Unsupported seller status.")

        self._store.update(updated)
        self._audit.add(
            AuditLog(
                id=uuid4(),
                actor_user_id=actor_user_id,
                action=action,
                target_type="seller_profile",
                target_id=updated.id,
                reason=reason,
            )
        )
        return updated
