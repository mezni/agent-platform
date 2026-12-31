from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from agent_platform.modules.execution.enums import ExecutionStatus


class ExecutionCreateRequest(BaseModel):
    agent: str = Field(min_length=2, max_length=80, pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
    version: str | None = Field(default=None, max_length=64)
    input: dict[str, Any] = Field(default_factory=dict)


class ExecutionTraceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    event_type: str
    message: str
    occurred_at: datetime
    metadata: dict[str, Any] = Field(
        validation_alias="event_metadata", serialization_alias="metadata"
    )


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    agent_slug: str
    agent_version: str
    status: ExecutionStatus
    output_data: dict[str, Any] | None
    error_code: str | None
    error_message: str | None
    requested_by: UUID
    correlation_id: UUID
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None


class ExecutionDetailResponse(ExecutionResponse):
    trace: list[ExecutionTraceResponse]


class ExecutionListResponse(BaseModel):
    items: list[ExecutionResponse]
    total: int
    offset: int
    limit: int
