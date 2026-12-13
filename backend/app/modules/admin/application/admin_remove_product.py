"""Admin moderation: remove any product marketplace-wide with an audit record."""

from uuid import uuid4

from app.modules.admin.domain.audit import AuditLog
from app.modules.admin.domain.errors import AdminNotFoundError
from app.modules.admin.ports.audit_log_repository import AuditLogRepository
from app.modules.catalog.domain.product import Product
from app.modules.catalog.ports.product_repository import ProductRepository


class AdminRemoveProduct:
    def __init__(
        self, repository: ProductRepository, audit_repository: AuditLogRepository
    ) -> None:
        self._repository = repository
        self._audit = audit_repository

    def execute(
        self, admin_user_id: object, product_id: object, reason: str
    ) -> Product:
        product = self._repository.get_by_id(product_id)
        if product is None:
            raise AdminNotFoundError("Product not found.")

        archived = product.archive()
        self._repository.archive(archived)
        self._audit.add(
            AuditLog(
                id=uuid4(),
                actor_user_id=admin_user_id,
                action="product_removed",
                target_type="product",
                target_id=product_id,
                reason=reason,
            )
        )
        return archived
