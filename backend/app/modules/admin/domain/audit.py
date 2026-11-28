"""Append-only audit entry for privileged actions."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(slots=True)
class AuditLog:
    id: object
    actor_user_id: object
    action: str
    target_type: str
    target_id: object
    reason: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
