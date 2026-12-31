from __future__ import annotations

import hashlib
import json
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.modules.agent_registry.application.errors import (
    AgentAlreadyExistsError,
    AgentNotFoundError,
    AgentVersionAlreadyExistsError,
    AgentVersionNotFoundError,
)
from agent_platform.modules.agent_registry.domain.definition import AgentDefinition
from agent_platform.modules.agent_registry.infrastructure.models import (
    AgentRecord,
    AgentVersionRecord,
)
from agent_platform.modules.agent_registry.infrastructure.repository import (
    SqlAlchemyAgentRegistryRepository,
)


class AgentRegistryService:
    """Application use cases for registering and discovering agent definitions.

    The service owns transaction boundaries. Repository methods only stage and
    flush changes; each successful write is committed here.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repository = SqlAlchemyAgentRegistryRepository(session)

    async def register_agent(
        self, definition: AgentDefinition, *, created_by: UUID | None = None
    ) -> AgentRecord:
        existing = await self._repository.get_by_slug(definition.id)
        if existing is not None:
            raise AgentAlreadyExistsError(f"agent '{definition.id}' is already registered")

        agent = AgentRecord(
            slug=definition.id,
            name=definition.name,
            description=definition.description,
            category=definition.category,
            owner=definition.metadata.owner,
            status=definition.status.value,
            created_by=created_by,
        )
        self._session.add(agent)
        try:
            await self._session.flush()
            version = self._make_version(
                agent_id=agent.id, definition=definition, created_by=created_by
            )
            self._session.add(version)
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise AgentAlreadyExistsError(f"agent '{definition.id}' is already registered") from exc
        await self._session.refresh(agent)
        return agent

    async def create_version(
        self,
        agent_slug: str,
        definition: AgentDefinition,
        *,
        created_by: UUID | None = None,
    ) -> AgentVersionRecord:
        agent = await self._repository.get_by_slug(agent_slug)
        if agent is None:
            raise AgentNotFoundError(f"agent '{agent_slug}' was not found")
        if definition.id != agent_slug:
            raise ValueError("definition id must match the registered agent slug")
        if await self._repository.get_version(agent.id, definition.version) is not None:
            raise AgentVersionAlreadyExistsError(
                f"version '{definition.version}' already exists for '{agent_slug}'"
            )

        version = self._make_version(
            agent_id=agent.id, definition=definition, created_by=created_by
        )
        self._session.add(version)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise AgentVersionAlreadyExistsError(
                f"version '{definition.version}' already exists for '{agent_slug}'"
            ) from exc
        await self._session.refresh(version)
        return version

    async def get_agent(self, slug: str) -> AgentRecord:
        agent = await self._repository.get_by_slug(slug)
        if agent is None:
            raise AgentNotFoundError(f"agent '{slug}' was not found")
        return agent

    async def list_agents(
        self,
        *,
        status: str | None = "published",
        category: str | None = None,
        search: str | None = None,
        capability: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[AgentRecord], int]:
        return await self._repository.list_agents(
            status=status,
            category=category,
            search=search,
            capability=capability,
            offset=offset,
            limit=limit,
        )

    async def get_published_agent(self, slug: str) -> tuple[AgentRecord, AgentVersionRecord]:
        agent = await self.get_agent(slug)
        versions = await self._repository.list_versions(agent.id, status="published")
        if not versions:
            raise AgentNotFoundError(f"published agent '{slug}' was not found")
        return agent, versions[0]

    async def list_published_versions(self, slug: str) -> list[AgentVersionRecord]:
        agent = await self.get_agent(slug)
        return await self._repository.list_versions(agent.id, status="published")

    async def get_published_version(self, slug: str, version: str) -> AgentVersionRecord:
        record = await self.get_version(slug, version)
        if record.status != "published":
            raise AgentVersionNotFoundError(
                f"published version '{version}' was not found for agent '{slug}'"
            )
        return record

    async def list_versions(self, slug: str) -> list[AgentVersionRecord]:
        agent = await self._repository.get_by_slug(slug)
        if agent is None:
            raise AgentNotFoundError(f"agent '{slug}' was not found")
        return await self._repository.list_versions(agent.id)

    async def get_version(self, slug: str, version: str) -> AgentVersionRecord:
        agent = await self._repository.get_by_slug(slug)
        if agent is None:
            raise AgentNotFoundError(f"agent '{slug}' was not found")
        record = await self._repository.get_version(agent.id, version)
        if record is None:
            raise AgentVersionNotFoundError(f"version '{version}' was not found for agent '{slug}'")
        return record

    @staticmethod
    def _make_version(
        *, agent_id: UUID, definition: AgentDefinition, created_by: UUID | None
    ) -> AgentVersionRecord:
        payload = definition.model_dump(mode="json")
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return AgentVersionRecord(
            agent_id=agent_id,
            version=definition.version,
            status=definition.status.value,
            definition=payload,
            definition_sha256=digest,
            created_by=created_by,
        )
