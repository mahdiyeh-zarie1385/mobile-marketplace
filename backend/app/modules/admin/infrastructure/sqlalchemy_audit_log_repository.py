"""SQLAlchemy audit-log adapter."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.infrastructure.database import AuditLogModel
from app.modules.admin.domain.audit import AuditLog
from app.modules.admin.ports.audit_log_repository import AuditLogRepository


def _to_domain(model: AuditLogModel) -> AuditLog:
    return AuditLog(
        id=UUID(model.id),
        actor_user_id=UUID(model.actor_user_id),
        action=model.action,
        target_type=model.target_type,
        target_id=model.target_id,
        reason=model.reason,
        created_at=model.created_at,
    )


class SqlAlchemyAuditLogRepository(AuditLogRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, entry: AuditLog) -> AuditLog:
        model = AuditLogModel(
            id=str(entry.id),
            actor_user_id=str(entry.actor_user_id),
            action=entry.action,
            target_type=entry.target_type,
            target_id=str(entry.target_id),
            reason=entry.reason,
            created_at=entry.created_at,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_domain(model)

    def list_by_target(self, target_type: str, target_id: object) -> list[AuditLog]:
        models = (
            self._session.query(AuditLogModel)
            .filter(
                AuditLogModel.target_type == target_type,
                AuditLogModel.target_id == str(target_id),
            )
            .order_by(AuditLogModel.created_at)
            .all()
        )
        return [_to_domain(model) for model in models]
