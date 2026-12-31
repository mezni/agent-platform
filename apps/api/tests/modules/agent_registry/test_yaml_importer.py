from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from agent_platform.modules.agent_registry.application.errors import (
    AgentNotFoundError,
    AgentVersionNotFoundError,
)
from agent_platform.modules.agent_registry.application.yaml_importer import import_agent_definitions

VALID_YAML = """\
schema_version: "1.0"
id: demo-agent
name: Demo Agent
description: A demonstration agent used to test YAML registration.
version: 1.0.0
category: engineering
status: draft
metadata:
  owner: platform-team
capabilities:
  - code-review
runtime:
  type: python
  entrypoint: demo:DemoAgent
"""


@dataclass
class Version:
    definition_sha256: str


class FakeService:
    def __init__(self):
        self.agents = {}
        self.versions = {}

    async def get_agent(self, slug):
        if slug not in self.agents:
            raise AgentNotFoundError(slug)
        return self.agents[slug]

    async def register_agent(self, definition, *, created_by=None):
        self.agents[definition.id] = definition
        self.versions[(definition.id, definition.version)] = Version(_digest(definition))

    async def get_version(self, slug, version):
        record = self.versions.get((slug, version))
        if record is None:
            raise AgentVersionNotFoundError(version)
        return record

    async def create_version(self, slug, definition, *, created_by=None):
        self.versions[(slug, definition.version)] = Version(_digest(definition))


def _digest(definition):
    import hashlib
    import json

    payload = json.dumps(
        definition.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode()).hexdigest()


@pytest.mark.asyncio
async def test_import_creates_agent(tmp_path: Path):
    folder = tmp_path / "demo-agent"
    folder.mkdir()
    (folder / "agent.yaml").write_text(VALID_YAML, encoding="utf-8")
    service = FakeService()

    report = await import_agent_definitions(tmp_path, service)

    assert report.succeeded
    assert report.created_agents == ["demo-agent"]
    assert report.discovered == 1


@pytest.mark.asyncio
async def test_import_is_idempotent(tmp_path: Path):
    folder = tmp_path / "demo-agent"
    folder.mkdir()
    (folder / "agent.yaml").write_text(VALID_YAML, encoding="utf-8")
    service = FakeService()

    first = await import_agent_definitions(tmp_path, service)
    second = await import_agent_definitions(tmp_path, service)

    assert first.created_agents == ["demo-agent"]
    assert second.unchanged == ["demo-agent@1.0.0"]


@pytest.mark.asyncio
async def test_import_rejects_changed_existing_version(tmp_path: Path):
    folder = tmp_path / "demo-agent"
    folder.mkdir()
    path = folder / "agent.yaml"
    path.write_text(VALID_YAML, encoding="utf-8")
    service = FakeService()
    await import_agent_definitions(tmp_path, service)

    path.write_text(VALID_YAML.replace("Demo Agent", "Changed Demo Agent"), encoding="utf-8")
    report = await import_agent_definitions(tmp_path, service)

    assert not report.succeeded
    assert "increment the agent version" in report.issues[0].message


@pytest.mark.asyncio
async def test_import_reports_invalid_yaml(tmp_path: Path):
    folder = tmp_path / "broken"
    folder.mkdir()
    (folder / "agent.yaml").write_text("id: [invalid", encoding="utf-8")

    report = await import_agent_definitions(tmp_path, FakeService())

    assert report.discovered == 1
    assert len(report.issues) == 1


@pytest.mark.asyncio
async def test_import_reports_duplicate_agent_ids(tmp_path: Path):
    for name in ("one", "two"):
        folder = tmp_path / name
        folder.mkdir()
        (folder / "agent.yaml").write_text(VALID_YAML, encoding="utf-8")

    report = await import_agent_definitions(tmp_path, FakeService())

    assert len(report.created_agents) == 1
    assert len(report.issues) == 1
    assert "duplicate agent id" in report.issues[0].message
