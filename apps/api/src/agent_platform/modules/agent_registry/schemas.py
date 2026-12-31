from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AgentVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    version: str
    status: str
    definition: dict[str, Any]
    definition_sha256: str
    created_at: datetime
    published_at: datetime | None


class AgentCatalogItem(BaseModel):
    id: UUID
    slug: str
    name: str
    description: str
    category: str
    owner: str
    status: str
    latest_version: str
    capabilities: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class AgentListResponse(BaseModel):
    items: list[AgentCatalogItem]
    total: int
    page: int
    page_size: int


class AgentDetailResponse(AgentCatalogItem):
    definition: dict[str, Any]
    definition_sha256: str
    published_at: datetime | None


class AgentVersionsResponse(BaseModel):
    agent: str
    items: list[AgentVersionResponse]


class AgentLifecycleResponse(BaseModel):
    slug: str
    status: str
