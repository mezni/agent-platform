from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.infrastructure.database.session import get_session
from agent_platform.modules.agent_registry.errors import (
    AgentNotFoundError,
    AgentVersionNotFoundError,
    InvalidAgentLifecycleTransitionError,
)
from agent_platform.modules.agent_registry.schemas import (
    AgentCatalogItem,
    AgentDetailResponse,
    AgentLifecycleResponse,
    AgentListResponse,
    AgentVersionResponse,
    AgentVersionsResponse,
)
from agent_platform.modules.agent_registry.service import AgentRegistryService
from agent_platform.modules.audit.enums import AuditEventCategory, AuditEventOutcome, AuditEventType
from agent_platform.modules.audit.event import AuditEvent
from agent_platform.modules.audit.repository import AuditRepository
from agent_platform.modules.identity.dependencies import CurrentUser
from agent_platform.modules.identity.permissions import require_permission

router = APIRouter(prefix="/agents", tags=["Agent Registry"])
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_registry_service(session: SessionDep) -> AgentRegistryService:
    return AgentRegistryService(session)


RegistryServiceDep = Annotated[AgentRegistryService, Depends(get_registry_service)]


def _catalog_item(agent, version) -> AgentCatalogItem:
    definition = version.definition
    metadata = definition.get("metadata", {})
    return AgentCatalogItem(
        id=agent.id,
        slug=agent.slug,
        name=agent.name,
        description=agent.description,
        category=agent.category,
        owner=agent.owner,
        status=agent.status,
        latest_version=version.version,
        capabilities=list(definition.get("capabilities", [])),
        tags=list(metadata.get("tags", [])),
        created_at=agent.created_at,
        updated_at=agent.updated_at,
    )


@router.get(
    "",
    dependencies=[Depends(require_permission("agent:discover"))],
)
async def discover_agents(
    user: CurrentUser,
    service: RegistryServiceDep,
    search: Annotated[str | None, Query(max_length=120)] = None,
    category: Annotated[str | None, Query(max_length=80)] = None,
    capability: Annotated[str | None, Query(max_length=80)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> AgentListResponse:
    """Discover published agents visible to an authenticated platform user."""
    agents, total = await service.list_agents(
        status="published",
        category=category,
        search=search,
        capability=capability,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
    items: list[AgentCatalogItem] = []
    for agent in agents:
        try:
            _, version = await service.get_published_agent(agent.slug)
        except AgentNotFoundError:
            continue
        items.append(_catalog_item(agent, version))
    return AgentListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get(
    "/{slug}",
    dependencies=[Depends(require_permission("agent:read"))],
)
async def get_agent(
    slug: str,
    user: CurrentUser,
    service: RegistryServiceDep,
) -> AgentDetailResponse:
    try:
        agent, version = await service.get_published_agent(slug)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    item = _catalog_item(agent, version)
    return AgentDetailResponse(
        **item.model_dump(),
        definition=version.definition,
        definition_sha256=version.definition_sha256,
        published_at=version.published_at,
    )


@router.get(
    "/{slug}/versions",
    dependencies=[Depends(require_permission("agent:read"))],
)
async def list_agent_versions(
    slug: str,
    user: CurrentUser,
    service: RegistryServiceDep,
) -> AgentVersionsResponse:
    try:
        versions = await service.list_published_versions(slug)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    if not versions:
        raise HTTPException(status_code=404, detail=f"published agent '{slug}' was not found")
    return AgentVersionsResponse(
        agent=slug,
        items=[AgentVersionResponse.model_validate(version) for version in versions],
    )


@router.get(
    "/{slug}/versions/{version}",
    dependencies=[Depends(require_permission("agent:read"))],
)
async def get_agent_version(
    slug: str,
    version: str,
    user: CurrentUser,
    service: RegistryServiceDep,
) -> AgentVersionResponse:
    try:
        record = await service.get_published_version(slug, version)
    except (AgentNotFoundError, AgentVersionNotFoundError) as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return AgentVersionResponse.model_validate(record)


@router.post(
    "/{slug}/versions/{version}/publish",
    dependencies=[Depends(require_permission("agent:publish"))],
)
async def publish_agent_version(
    slug: str,
    version: str,
    user: CurrentUser,
    service: RegistryServiceDep,
    session: SessionDep,
) -> AgentVersionResponse:
    try:
        record = await service.publish_version(slug, version, published_by=user.id)
    except (AgentNotFoundError, AgentVersionNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidAgentLifecycleTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await AuditRepository(session).add(
        AuditEvent(
            event_type=AuditEventType.AGENT_VERSION_PUBLISHED,
            category=AuditEventCategory.AGENT_REGISTRY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_id=user.id,
            resource_type="agent",
            resource_id=slug,
            metadata={"version": version},
        )
    )
    await session.commit()
    return AgentVersionResponse.model_validate(record)


@router.post(
    "/{slug}/deprecate",
    dependencies=[Depends(require_permission("agent:deprecate"))],
)
async def deprecate_agent(
    slug: str,
    user: CurrentUser,
    service: RegistryServiceDep,
    session: SessionDep,
) -> AgentLifecycleResponse:
    try:
        agent = await service.deprecate_agent(slug)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidAgentLifecycleTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await AuditRepository(session).add(
        AuditEvent(
            event_type=AuditEventType.AGENT_DEPRECATED,
            category=AuditEventCategory.AGENT_REGISTRY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_id=user.id,
            resource_type="agent",
            resource_id=slug,
        )
    )
    await session.commit()
    return AgentLifecycleResponse(slug=agent.slug, status=agent.status)


@router.post(
    "/{slug}/archive",
    dependencies=[Depends(require_permission("agent:archive"))],
)
async def archive_agent(
    slug: str,
    user: CurrentUser,
    service: RegistryServiceDep,
    session: SessionDep,
) -> AgentLifecycleResponse:
    try:
        agent = await service.archive_agent(slug)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidAgentLifecycleTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await AuditRepository(session).add(
        AuditEvent(
            event_type=AuditEventType.AGENT_ARCHIVED,
            category=AuditEventCategory.AGENT_REGISTRY,
            outcome=AuditEventOutcome.SUCCESS,
            actor_id=user.id,
            resource_type="agent",
            resource_id=slug,
        )
    )
    await session.commit()
    return AgentLifecycleResponse(slug=agent.slug, status=agent.status)
