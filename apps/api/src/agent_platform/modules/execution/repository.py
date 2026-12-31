from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from agent_platform.modules.execution.domain import ExecutionTraceEvent
from agent_platform.modules.execution.models import ExecutionRecord, ExecutionTraceRecord


class ExecutionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add_execution(self, record: ExecutionRecord) -> None:
        self.session.add(record)
        await self.session.flush()

    async def get(self, execution_id: UUID) -> ExecutionRecord | None:
        statement = (
            select(ExecutionRecord)
            .options(selectinload(ExecutionRecord.trace_events))
            .where(ExecutionRecord.id == execution_id)
        )
        return await self.session.scalar(statement)

    async def add_trace(self, event: ExecutionTraceEvent) -> ExecutionTraceRecord:
        record = ExecutionTraceRecord(
            id=event.event_id,
            execution_id=event.execution_id,
            event_type=event.event_type.value,
            message=event.message,
            occurred_at=event.occurred_at,
            event_metadata=event.metadata,
        )
        self.session.add(record)
        await self.session.flush()
        return record

    async def list_for_user(
        self, user_id: UUID, *, offset: int, limit: int
    ) -> tuple[list[ExecutionRecord], int]:
        base = select(ExecutionRecord).where(ExecutionRecord.requested_by == user_id)
        total = int(
            await self.session.scalar(select(func.count()).select_from(base.subquery())) or 0
        )
        result = await self.session.scalars(
            base.order_by(ExecutionRecord.created_at.desc()).offset(offset).limit(limit)
        )
        return list(result.all()), total
