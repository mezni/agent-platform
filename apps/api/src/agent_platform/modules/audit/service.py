from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.models import AuditEventModel
from agent_platform.modules.audit.repository import AuditRepository

_SENSITIVE_KEYS = {
    "password",
    "secret",
    "token",
    "api_key",
    "authorization",
    "credential",
    "access_token",
    "refresh_token",
}
_MAX_METADATA_DEPTH = 6
_MAX_METADATA_ITEMS = 100
_MAX_STRING_LENGTH = 2000


def sanitize_metadata(value: Any, *, depth: int = 0) -> Any:
    """Return JSON-safe metadata with common credential fields redacted."""
    if depth > _MAX_METADATA_DEPTH:
        return "[TRUNCATED]"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value[:_MAX_STRING_LENGTH]
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for index, (key, item) in enumerate(value.items()):
            if index >= _MAX_METADATA_ITEMS:
                cleaned["_truncated"] = True
                break
            safe_key = str(key)[:120]
            if any(token in safe_key.lower() for token in _SENSITIVE_KEYS):
                cleaned[safe_key] = "[REDACTED]"
            else:
                cleaned[safe_key] = sanitize_metadata(item, depth=depth + 1)
        return cleaned
    if isinstance(value, (list, tuple)):
        return [sanitize_metadata(item, depth=depth + 1) for item in value[:_MAX_METADATA_ITEMS]]
    return str(value)[:_MAX_STRING_LENGTH]


class AuditService:
    """Application service for append-only audit writes and filtered reads."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repository = AuditRepository(session)

    async def record(self, event: AuditEvent) -> AuditEventModel:
        # Build a sanitized immutable replacement before handing data to JSONB.
        safe_event = AuditEvent(
            event_type=event.event_type,
            category=event.category,
            outcome=event.outcome,
            actor_id=event.actor_id,
            actor_type=event.actor_type,
            resource_type=event.resource_type,
            resource_id=event.resource_id,
            severity=event.severity,
            event_id=event.event_id,
            occurred_at=event.occurred_at,
            correlation_id=event.correlation_id,
            execution_id=event.execution_id,
            source=event.source,
            ip_address=event.ip_address,
            metadata=sanitize_metadata(dict(event.metadata)),
        )
        await self._repository.add(safe_event)
        await self._session.commit()
        record = await self._repository.get_by_id(safe_event.event_id)
        if record is None:
            raise RuntimeError("audit event was not visible after commit")
        return record

    async def list_events(
        self,
        *,
        actor_id: UUID | None = None,
        event_type: str | None = None,
        category: str | None = None,
        outcome: str | None = None,
        resource_type: str | None = None,
        resource_id: str | None = None,
        execution_id: UUID | None = None,
        correlation_id: UUID | None = None,
        occurred_from: datetime | None = None,
        occurred_to: datetime | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[AuditEventModel], int]:
        if offset < 0 or not 1 <= limit <= 200:
            raise ValueError("offset must be >= 0 and limit must be between 1 and 200")
        statement = select(AuditEventModel)
        filters = (
            (actor_id, AuditEventModel.actor_id),
            (event_type, AuditEventModel.event_type),
            (category, AuditEventModel.category),
            (outcome, AuditEventModel.outcome),
            (resource_type, AuditEventModel.resource_type),
            (resource_id, AuditEventModel.resource_id),
            (execution_id, AuditEventModel.execution_id),
            (correlation_id, AuditEventModel.correlation_id),
        )
        for value, column in filters:
            if value is not None:
                statement = statement.where(column == value)
        if occurred_from is not None:
            statement = statement.where(AuditEventModel.occurred_at >= occurred_from)
        if occurred_to is not None:
            statement = statement.where(AuditEventModel.occurred_at <= occurred_to)
        from sqlalchemy import func

        count_statement = select(func.count()).select_from(statement.subquery())
        total = int(await self._session.scalar(count_statement) or 0)
        result = await self._session.scalars(
            statement.order_by(AuditEventModel.occurred_at.desc(), AuditEventModel.event_id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.all()), total
