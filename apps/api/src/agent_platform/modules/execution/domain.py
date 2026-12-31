from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from agent_platform.modules.execution.enums import ExecutionStatus, TraceEventType


@dataclass(frozen=True, slots=True)
class ExecutionTraceEvent:
    execution_id: UUID
    event_type: TraceEventType
    message: str
    event_id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class RuntimeResult:
    output: dict[str, Any]
    summary: str


@dataclass(frozen=True, slots=True)
class ExecutionSnapshot:
    id: UUID
    agent_slug: str
    agent_version: str
    status: ExecutionStatus
    input_data: dict[str, Any]
    output_data: dict[str, Any] | None
    error_code: str | None
    error_message: str | None
    requested_by: UUID
    correlation_id: UUID
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
