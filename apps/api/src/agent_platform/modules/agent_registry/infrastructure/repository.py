from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.agent_registry.infrastructure.models import (
    AgentRecord,
    AgentVersionRecord,
)


class SqlAlchemyAgentRegistryRepository:
    """Persistence operations for agents and immutable version snapshots."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_slug(self, slug: str) -> AgentRecord | None:
        result = await self._session.execute(select(AgentRecord).where(AgentRecord.slug == slug))
        return result.scalar_one_or_none()

    async def get_version(self, agent_id, version: str) -> AgentVersionRecord | None:
        result = await self._session.execute(
            select(AgentVersionRecord).where(
                AgentVersionRecord.agent_id == agent_id,
                AgentVersionRecord.version == version,
            )
        )
        return result.scalar_one_or_none()

    async def list_versions(
        self, agent_id, *, status: str | None = None
    ) -> list[AgentVersionRecord]:
        statement = select(AgentVersionRecord).where(AgentVersionRecord.agent_id == agent_id)
        if status is not None:
            statement = statement.where(AgentVersionRecord.status == status)
        statement = statement.order_by(
            AgentVersionRecord.created_at.desc(), AgentVersionRecord.version.desc()
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def list_agents(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        search: str | None = None,
        capability: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[AgentRecord], int]:
        statement = select(AgentRecord)
        count_statement = select(func.count()).select_from(AgentRecord)

        filters = []
        if status is not None:
            filters.append(AgentRecord.status == status)
        if category is not None:
            filters.append(AgentRecord.category == category)
        if search:
            pattern = f"%{search}%"
            filters.append(
                or_(
                    AgentRecord.slug.ilike(pattern),
                    AgentRecord.name.ilike(pattern),
                    AgentRecord.description.ilike(pattern),
                )
            )
        if capability:
            matching_versions = select(AgentVersionRecord.agent_id).where(
                AgentVersionRecord.status == "published",
                AgentVersionRecord.definition["capabilities"].contains([capability]),
            )
            filters.append(AgentRecord.id.in_(matching_versions))

        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)

        total = int((await self._session.scalar(count_statement)) or 0)
        statement = statement.order_by(AgentRecord.slug).offset(offset).limit(limit)
        result = await self._session.execute(statement)
        return list(result.scalars().all()), total

    async def add_agent(self, agent: AgentRecord) -> None:
        self._session.add(agent)
        await self._session.flush()

    async def add_version(self, version: AgentVersionRecord) -> None:
        self._session.add(version)
        await self._session.flush()
