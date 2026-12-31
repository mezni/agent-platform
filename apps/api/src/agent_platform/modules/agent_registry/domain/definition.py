from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from agent_platform.modules.agent_registry.domain.enums import (
    AgentStatus,
    HookEvent,
    RuntimeType,
)

_ID_PATTERN = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
_SEMVER_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class AgentMetadata(ContractModel):
    owner: str = Field(min_length=2, max_length=120)
    team: str | None = Field(default=None, min_length=2, max_length=120)
    tags: tuple[str, ...] = Field(default_factory=tuple, max_length=30)
    documentation: str | None = Field(default=None, max_length=2048)


class RuntimeDefinition(ContractModel):
    type: RuntimeType
    entrypoint: str = Field(min_length=3, max_length=300)
    python_version: str = Field(default="3.12", pattern=r"^3\.(1[0-9]|[2-9][0-9])$")

    @field_validator("entrypoint")
    @classmethod
    def validate_entrypoint(cls, value: str) -> str:
        if ":" not in value:
            raise ValueError("entrypoint must use the 'module:ClassName' format")
        module, symbol = value.split(":", maxsplit=1)
        if not module or not symbol:
            raise ValueError("entrypoint must contain both module and symbol")
        return value


class PermissionDefinition(ContractModel):
    required: tuple[str, ...] = Field(default_factory=tuple, max_length=50)
    sensitive: bool = False

    @field_validator("required")
    @classmethod
    def validate_permissions(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        for permission in values:
            if not re.fullmatch(r"[a-z][a-z0-9_-]*:[a-z][a-z0-9_-]*", permission):
                raise ValueError(f"invalid permission identifier: {permission}")
        if len(set(values)) != len(values):
            raise ValueError("permissions must be unique")
        return values


class HookDefinition(ContractModel):
    event: HookEvent
    handler: str = Field(min_length=3, max_length=300)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("handler")
    @classmethod
    def validate_handler(cls, value: str) -> str:
        if ":" not in value:
            raise ValueError("hook handler must use the 'module:function' format")
        return value


class KnowledgeSourceDefinition(ContractModel):
    id: str = Field(min_length=2, max_length=80)
    type: str = Field(min_length=2, max_length=40)
    description: str = Field(min_length=3, max_length=500)
    required: bool = True

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str) -> str:
        if not _ID_PATTERN.fullmatch(value):
            raise ValueError("knowledge source id must be kebab-case")
        return value


class AgentDefinition(ContractModel):
    schema_version: str = "1.0"
    id: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=10, max_length=1000)
    version: str
    category: str = Field(min_length=2, max_length=80)
    status: AgentStatus = AgentStatus.DRAFT
    metadata: AgentMetadata
    capabilities: tuple[str, ...] = Field(min_length=1, max_length=50)
    runtime: RuntimeDefinition
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    permissions: PermissionDefinition = Field(default_factory=PermissionDefinition)
    hooks: tuple[HookDefinition, ...] = Field(default_factory=tuple, max_length=30)
    knowledge: tuple[KnowledgeSourceDefinition, ...] = Field(default_factory=tuple, max_length=30)

    @field_validator("id")
    @classmethod
    def validate_agent_id(cls, value: str) -> str:
        if not _ID_PATTERN.fullmatch(value):
            raise ValueError("agent id must be lowercase kebab-case")
        return value

    @field_validator("version")
    @classmethod
    def validate_semver(cls, value: str) -> str:
        if not _SEMVER_PATTERN.fullmatch(value):
            raise ValueError("version must follow Semantic Versioning (for example 1.0.0)")
        return value

    @field_validator("capabilities")
    @classmethod
    def validate_capabilities(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(values)) != len(values):
            raise ValueError("capabilities must be unique")
        for capability in values:
            if not _ID_PATTERN.fullmatch(capability):
                raise ValueError(f"invalid capability identifier: {capability}")
        return values

    @model_validator(mode="after")
    def validate_schema_objects(self) -> AgentDefinition:
        for field_name in ("input_schema", "output_schema"):
            schema = getattr(self, field_name)
            if schema and schema.get("type") != "object":
                raise ValueError(f"{field_name} must describe a JSON object schema")
        knowledge_ids = [source.id for source in self.knowledge]
        if len(set(knowledge_ids)) != len(knowledge_ids):
            raise ValueError("knowledge source ids must be unique")
        return self
