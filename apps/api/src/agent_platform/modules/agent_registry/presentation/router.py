from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from agent_platform.infrastructure.database.session import get_session
from agent_platform.modules.agent_registry.application.errors import (
    AgentNotFoundError,
    AgentVersionNotFoundError,
)
from agent_platform.modules.agent_registry.application.service import AgentRegistryService
from agent_platform.modules.agent_registry.presentation.schemas import (
    AgentCatalogItem,
    AgentDetailResponse,
    AgentListResponse,
    AgentVersionResponse,
    AgentVersionsResponse,
)
from agent_platform.modules.identity.dependencies import CurrentUser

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


@router.get("", response_model=AgentListResponse)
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


@router.get("/{slug}", response_model=AgentDetailResponse)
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


@router.get("/{slug}/versions", response_model=AgentVersionsResponse)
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


@router.get("/{slug}/versions/{version}", response_model=AgentVersionResponse)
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
