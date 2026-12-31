from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any
from uuid import UUID, uuid4

from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventSeverity,
    AuditEventType,
)


@dataclass(frozen=True, slots=True)
class AuditEvent:
    event_type: AuditEventType
    category: AuditEventCategory
    outcome: AuditEventOutcome

    actor_id: UUID | None = None
    actor_type: str = "user"

    resource_type: str | None = None
    resource_id: str | None = None

    severity: AuditEventSeverity = AuditEventSeverity.INFO

    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    correlation_id: UUID | None = None
    execution_id: UUID | None = None

    source: str | None = None
    ip_address: str | None = None

    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.occurred_at.tzinfo is None:
            raise ValueError("occurred_at must be timezone-aware")

        if not self.actor_type.strip():
            raise ValueError("actor_type cannot be empty")

        if self.resource_type == "":
            raise ValueError("resource_type cannot be empty")

        if self.resource_id == "":
            raise ValueError("resource_id cannot be empty")
        object.__setattr__(self, "metadata", MappingProxyType(deepcopy(dict(self.metadata))))
