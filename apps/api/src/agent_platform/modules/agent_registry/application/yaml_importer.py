from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

import yaml
from pydantic import ValidationError

from agent_platform.modules.agent_registry.application.errors import (
    AgentAlreadyExistsError,
    AgentNotFoundError,
    AgentVersionAlreadyExistsError,
    AgentVersionNotFoundError,
)
from agent_platform.modules.agent_registry.application.yaml_loader import load_agent_yaml
from agent_platform.modules.agent_registry.domain.definition import AgentDefinition


class RegistryService(Protocol):
    async def register_agent(self, definition: AgentDefinition, *, created_by=None): ...

    async def create_version(
        self, agent_slug: str, definition: AgentDefinition, *, created_by=None
    ): ...

    async def get_agent(self, slug: str): ...

    async def get_version(self, slug: str, version: str): ...


@dataclass(slots=True)
class ImportIssue:
    path: str
    message: str


@dataclass(slots=True)
class ImportReport:
    discovered: int = 0
    created_agents: list[str] = field(default_factory=list)
    created_versions: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    issues: list[ImportIssue] = field(default_factory=list)

    @property
    def succeeded(self) -> bool:
        return not self.issues


def _definition_digest(definition: AgentDefinition) -> str:
    canonical = json.dumps(
        definition.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


async def import_agent_definitions(
    directory: str | Path,
    service: RegistryService,
    *,
    created_by=None,
) -> ImportReport:
    """Validate and import every agent.yaml under a directory.

    Import is idempotent: an identical existing version is reported unchanged.
    A changed definition with an already registered version is rejected; published
    or existing version snapshots are never silently overwritten.
    """
    root = Path(directory).expanduser().resolve()
    report = ImportReport()
    if not root.exists() or not root.is_dir():
        report.issues.append(ImportIssue(str(root), "agent definitions directory does not exist"))
        return report

    paths = sorted(root.rglob("agent.yaml"))
    report.discovered = len(paths)
    if not paths:
        report.issues.append(ImportIssue(str(root), "no agent.yaml files were found"))
        return report

    seen_ids: dict[str, Path] = {}
    for path in paths:
        relative_path = str(path.relative_to(root))
        try:
            definition = load_agent_yaml(path)
        except (OSError, UnicodeError, ValueError, ValidationError, yaml.YAMLError) as exc:
            report.issues.append(ImportIssue(relative_path, str(exc)))
            continue

        previous_path = seen_ids.get(definition.id)
        if previous_path is not None:
            report.issues.append(
                ImportIssue(
                    relative_path,
                    f"duplicate agent id '{definition.id}' also declared in "
                    f"'{previous_path.relative_to(root)}'",
                )
            )
            continue
        seen_ids[definition.id] = path

        identity = f"{definition.id}@{definition.version}"
        try:
            try:
                agent = await service.get_agent(definition.id)
            except AgentNotFoundError:
                await service.register_agent(definition, created_by=created_by)
                report.created_agents.append(definition.id)
                continue

            try:
                existing_version = await service.get_version(definition.id, definition.version)
            except AgentVersionNotFoundError:
                existing_version = None

            if existing_version is not None:
                expected = _definition_digest(definition)
                stored = getattr(existing_version, "definition_sha256", None)
                if stored == expected:
                    report.unchanged.append(identity)
                else:
                    report.issues.append(
                        ImportIssue(
                            relative_path,
                            f"{identity} already exists with different content; "
                            "increment the agent version instead of overwriting it",
                        )
                    )
                continue

            await service.create_version(definition.id, definition, created_by=created_by)
            report.created_versions.append(identity)
        except (AgentAlreadyExistsError, AgentVersionAlreadyExistsError) as exc:
            report.issues.append(ImportIssue(relative_path, str(exc)))
        except Exception as exc:
            report.issues.append(ImportIssue(relative_path, f"import failed: {exc}"))

    return report
