from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.models import AuditEventModel


class AuditRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, event: AuditEvent) -> None:
        model = AuditEventModel(
            event_id=event.event_id,
            event_type=event.event_type.value,
            category=event.category.value,
            outcome=event.outcome.value,
            actor_id=event.actor_id,
            actor_type=event.actor_type,
            resource_type=event.resource_type,
            resource_id=event.resource_id,
            severity=event.severity.value,
            occurred_at=event.occurred_at,
            correlation_id=event.correlation_id,
            execution_id=event.execution_id,
            source=event.source,
            ip_address=event.ip_address,
            event_metadata=dict(event.metadata),
        )

        self.session.add(model)
        await self.session.flush()

    async def get_by_id(self, event_id: UUID) -> AuditEventModel | None:
        return await self.session.get(AuditEventModel, event_id)

    async def list_by_actor(
        self,
        actor_id: UUID,
        *,
        limit: int = 100,
    ) -> list[AuditEventModel]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        statement = (
            select(AuditEventModel)
            .where(AuditEventModel.actor_id == actor_id)
            .order_by(AuditEventModel.occurred_at.desc())
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all())

    async def list_by_resource(
        self,
        resource_type: str,
        resource_id: str,
        *,
        limit: int = 100,
    ) -> list[AuditEventModel]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        statement = (
            select(AuditEventModel)
            .where(
                AuditEventModel.resource_type == resource_type,
                AuditEventModel.resource_id == resource_id,
            )
            .order_by(AuditEventModel.occurred_at.desc())
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all())

    async def list_by_correlation(
        self,
        correlation_id: UUID,
        *,
        limit: int = 500,
    ) -> list[AuditEventModel]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        statement = (
            select(AuditEventModel)
            .where(AuditEventModel.correlation_id == correlation_id)
            .order_by(AuditEventModel.occurred_at.asc())
            .limit(limit)
        )

        result = await self.session.scalars(statement)
        return list(result.all())
