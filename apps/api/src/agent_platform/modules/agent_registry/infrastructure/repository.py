from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.agent_registry.infrastructure.models import (
    AgentRecord,
    AgentVersionRecord,
)


class SqlAlchemyAgentRegistryRepository:
    """Persistence operations for agents and their version snapshots."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_slug(self, slug: str) -> AgentRecord | None:
        result = await self._session.execute(select(AgentRecord).where(AgentRecord.slug == slug))
        return result.scalar_one_or_none()

    async def get_by_id(self, agent_id: UUID) -> AgentRecord | None:
        result = await self._session.execute(select(AgentRecord).where(AgentRecord.id == agent_id))
        return result.scalar_one_or_none()

    async def get_version(self, agent_id: UUID, version: str) -> AgentVersionRecord | None:
        statement = select(AgentVersionRecord).where(
            AgentVersionRecord.agent_id == agent_id,
            AgentVersionRecord.version == version,
        )
        result = await self._session.execute(statement)
        return result.scalar_one_or_none()

    async def list_versions(self, agent_id: UUID) -> list[AgentVersionRecord]:
        statement = (
            select(AgentVersionRecord)
            .where(AgentVersionRecord.agent_id == agent_id)
            .order_by(AgentVersionRecord.created_at.desc(), AgentVersionRecord.version.desc())
        )
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def list_agents(self, *, status: str | None = None) -> list[AgentRecord]:
        statement = select(AgentRecord).order_by(AgentRecord.slug)
        if status is not None:
            statement = statement.where(AgentRecord.status == status)
        result = await self._session.execute(statement)
        return list(result.scalars().all())

    async def add_agent(self, agent: AgentRecord) -> None:
        self._session.add(agent)
        await self._session.flush()

    async def add_version(self, version: AgentVersionRecord) -> None:
        self._session.add(version)
        await self._session.flush()
