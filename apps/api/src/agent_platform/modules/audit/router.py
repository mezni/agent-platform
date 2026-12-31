from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.infrastructure.database.session import get_session
from agent_platform.modules.audit.schemas import AuditEventListResponse, AuditEventResponse
from agent_platform.modules.audit.service import AuditService
from agent_platform.modules.identity.permissions import require_permission
from agent_platform.modules.identity.roles import Permission

router = APIRouter(prefix="/audit", tags=["Audit"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/events", response_model=AuditEventListResponse)
async def list_audit_events(
    session: SessionDep,
    _: Annotated[None, Depends(require_permission(Permission.AUDIT_READ))],
    actor_id: UUID | None = None,
    event_type: Annotated[str | None, Query(max_length=120)] = None,
    category: Annotated[str | None, Query(max_length=50)] = None,
    outcome: Annotated[str | None, Query(max_length=30)] = None,
    resource_type: Annotated[str | None, Query(max_length=100)] = None,
    resource_id: Annotated[str | None, Query(max_length=255)] = None,
    execution_id: UUID | None = None,
    correlation_id: UUID | None = None,
    occurred_from: datetime | None = None,
    occurred_to: datetime | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> AuditEventListResponse:
    if occurred_from and occurred_to and occurred_from > occurred_to:
        raise HTTPException(status_code=422, detail="occurred_from must not exceed occurred_to")
    items, total = await AuditService(session).list_events(
        actor_id=actor_id,
        event_type=event_type,
        category=category,
        outcome=outcome,
        resource_type=resource_type,
        resource_id=resource_id,
        execution_id=execution_id,
        correlation_id=correlation_id,
        occurred_from=occurred_from,
        occurred_to=occurred_to,
        offset=offset,
        limit=limit,
    )
    return AuditEventListResponse(
        items=[AuditEventResponse.model_validate(item) for item in items],
        total=total,
        offset=offset,
        limit=limit,
    )
