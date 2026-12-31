from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.infrastructure.database.session import get_session
from agent_platform.modules.agent_registry.errors import (
    AgentNotFoundError,
    AgentVersionNotFoundError,
)
from agent_platform.modules.execution.errors import ExecutionNotFoundError
from agent_platform.modules.execution.schemas import (
    ExecutionCreateRequest,
    ExecutionDetailResponse,
    ExecutionListResponse,
    ExecutionResponse,
    ExecutionTraceResponse,
)
from agent_platform.modules.execution.service import ExecutionService
from agent_platform.modules.identity.dependencies import CurrentUser
from agent_platform.modules.identity.permissions import require_permission
from agent_platform.modules.identity.roles import Permission

router = APIRouter(prefix="/executions", tags=["Agent Execution"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "",
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permission(Permission.AGENT_EXECUTE))],
)
async def create_execution(
    payload: ExecutionCreateRequest,
    user: CurrentUser,
    session: SessionDep,
) -> ExecutionResponse:
    try:
        record = await ExecutionService(session).execute(
            agent_slug=payload.agent,
            version=payload.version,
            input_data=payload.input,
            requested_by=user.id,
        )
    except (AgentNotFoundError, AgentVersionNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return ExecutionResponse.model_validate(record)


@router.get("", response_model=ExecutionListResponse)
async def list_executions(
    user: CurrentUser,
    session: SessionDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> ExecutionListResponse:
    items, total = await ExecutionService(session).list(
        requested_by=user.id,
        offset=offset,
        limit=limit,
    )
    return ExecutionListResponse(
        items=[ExecutionResponse.model_validate(item) for item in items],
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/{execution_id}", response_model=ExecutionDetailResponse)
async def get_execution(
    execution_id: UUID,
    user: CurrentUser,
    session: SessionDep,
) -> ExecutionDetailResponse:
    try:
        record = await ExecutionService(session).get(
            execution_id,
            requested_by=user.id,
        )
    except ExecutionNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Execution not found") from exc
    return ExecutionDetailResponse(
        **ExecutionResponse.model_validate(record).model_dump(),
        trace=[ExecutionTraceResponse.model_validate(item) for item in record.trace_events],
    )
