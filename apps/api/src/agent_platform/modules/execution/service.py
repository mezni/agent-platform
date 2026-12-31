from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.agent_registry.service import AgentRegistryService
from agent_platform.modules.audit.enums import (
    AuditEventCategory,
    AuditEventOutcome,
    AuditEventSeverity,
    AuditEventType,
)
from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.repository import AuditRepository
from agent_platform.modules.audit.service import sanitize_metadata
from agent_platform.modules.execution.domain import ExecutionTraceEvent
from agent_platform.modules.execution.enums import ExecutionStatus, TraceEventType
from agent_platform.modules.execution.errors import ExecutionNotFoundError
from agent_platform.modules.execution.models import ExecutionRecord
from agent_platform.modules.execution.repository import ExecutionRepository
from agent_platform.modules.execution.runtime import AgentRuntime, DemoRuntime


class ExecutionService:
    """Coordinates published-agent invocation, lifecycle persistence and tracing."""

    def __init__(self, session: AsyncSession, runtime: AgentRuntime | None = None) -> None:
        self._session = session
        self._repository = ExecutionRepository(session)
        self._registry = AgentRegistryService(session)
        self._runtime = runtime or DemoRuntime()

    async def execute(
        self,
        *,
        agent_slug: str,
        version: str | None,
        input_data: dict,
        requested_by: UUID,
    ) -> ExecutionRecord:
        if len(input_data) > 100:
            raise ValueError("input contains too many top-level fields")
        if len(str(input_data)) > 100_000:
            raise ValueError("input payload exceeds 100 KB")

        agent, selected = await self._registry.get_published_agent(agent_slug)
        if version is not None:
            selected = await self._registry.get_published_version(agent_slug, version)

        execution_id = uuid4()
        correlation_id = uuid4()
        now = datetime.now(UTC)
        record = ExecutionRecord(
            id=execution_id,
            agent_slug=agent.slug,
            agent_version=selected.version,
            status=ExecutionStatus.QUEUED.value,
            input_data=sanitize_metadata(input_data),
            output_data=None,
            error_code=None,
            error_message=None,
            requested_by=requested_by,
            correlation_id=correlation_id,
            created_at=now,
            started_at=None,
            completed_at=None,
        )
        await self._repository.add_execution(record)
        await self._trace(execution_id, TraceEventType.ACCEPTED, "Execution accepted")
        record.status = ExecutionStatus.RUNNING.value
        record.started_at = datetime.now(UTC)
        await self._trace(execution_id, TraceEventType.STARTED, "Execution started")
        # Persist the running state before invoking the runtime adapter.
        await self._session.commit()

        await self._trace(execution_id, TraceEventType.INPUT_VALIDATED, "Input envelope validated")
        await self._trace(execution_id, TraceEventType.RUNTIME_STARTED, "Runtime adapter invoked")
        try:
            result = await self._runtime.invoke(
                agent_slug=agent.slug,
                version=selected.version,
                input_data=sanitize_metadata(input_data),
            )
        except Exception as exc:
            record.status = ExecutionStatus.FAILED.value
            record.error_code = "RUNTIME_FAILURE"
            record.error_message = "Agent runtime execution failed"
            record.completed_at = datetime.now(UTC)
            await self._trace(execution_id, TraceEventType.FAILED, "Runtime execution failed")
            await AuditRepository(self._session).add(
                AuditEvent(
                    event_type=AuditEventType.AGENT_EXECUTION_FAILED,
                    category=AuditEventCategory.AGENT_EXECUTION,
                    outcome=AuditEventOutcome.FAILURE,
                    actor_id=requested_by,
                    resource_type="agent",
                    resource_id=agent.slug,
                    severity=AuditEventSeverity.ERROR,
                    execution_id=execution_id,
                    correlation_id=correlation_id,
                    metadata={
                        "agent_version": selected.version,
                        "error_type": type(exc).__name__,
                    },
                )
            )
            await self._session.commit()
            await self._session.refresh(record)
            return record

        record.output_data = result.output
        record.status = ExecutionStatus.SUCCEEDED.value
        record.completed_at = datetime.now(UTC)
        await self._trace(execution_id, TraceEventType.RUNTIME_COMPLETED, result.summary)
        await self._trace(execution_id, TraceEventType.COMPLETED, "Execution completed")
        await AuditRepository(self._session).add(
            AuditEvent(
                event_type=AuditEventType.AGENT_EXECUTION_COMPLETED,
                category=AuditEventCategory.AGENT_EXECUTION,
                outcome=AuditEventOutcome.SUCCESS,
                actor_id=requested_by,
                resource_type="agent",
                resource_id=agent.slug,
                execution_id=execution_id,
                correlation_id=correlation_id,
                metadata={"agent_version": selected.version},
            )
        )
        await self._session.commit()
        await self._session.refresh(record)
        return record

    async def get(
        self, execution_id: UUID, *, requested_by: UUID, allow_any: bool = False
    ) -> ExecutionRecord:
        record = await self._repository.get(execution_id)
        if record is None or (not allow_any and record.requested_by != requested_by):
            raise ExecutionNotFoundError("Execution not found")
        return record

    async def list(self, *, requested_by: UUID, offset: int, limit: int):
        return await self._repository.list_for_user(requested_by, offset=offset, limit=limit)

    async def _trace(self, execution_id: UUID, event_type: TraceEventType, message: str) -> None:
        await self._repository.add_trace(
            ExecutionTraceEvent(execution_id=execution_id, event_type=event_type, message=message)
        )
