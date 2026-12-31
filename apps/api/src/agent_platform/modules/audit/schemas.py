from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventSeverity,
    AuditEventType,
)


class AuditEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    event_id: UUID
    event_type: AuditEventType
    category: AuditEventCategory
    outcome: AuditEventOutcome
    actor_id: UUID | None
    actor_type: str
    resource_type: str | None
    resource_id: str | None
    severity: AuditEventSeverity
    occurred_at: datetime
    correlation_id: UUID | None
    execution_id: UUID | None
    source: str | None
    metadata: dict[str, Any] = Field(
        validation_alias="event_metadata",
        serialization_alias="metadata",
    )


class AuditEventListResponse(BaseModel):
    items: list[AuditEventResponse]
    total: int
    offset: int
    limit: int
