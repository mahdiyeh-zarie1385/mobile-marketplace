"""Port for audit-log persistence."""

from typing import Protocol, runtime_checkable

from app.modules.admin.domain.audit import AuditLog


@runtime_checkable
class AuditLogRepository(Protocol):
    def add(self, entry: AuditLog) -> AuditLog: ...

    def list_by_target(self, target_type: str, target_id: object) -> list[AuditLog]: ...
