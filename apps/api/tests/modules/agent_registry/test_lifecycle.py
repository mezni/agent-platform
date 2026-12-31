from types import SimpleNamespace
from uuid import uuid4

import pytest

from agent_platform.modules.agent_registry.errors import InvalidAgentLifecycleTransitionError
from agent_platform.modules.agent_registry.service import AgentRegistryService


class FakeSession:
    def __init__(self):
        self.commits = 0

    async def commit(self):
        self.commits += 1

    async def refresh(self, _):
        return None

    async def rollback(self):
        return None


class FakeRepository:
    def __init__(self, agent, versions):
        self.agent = agent
        self.versions = versions

    async def get_by_slug(self, _):
        return self.agent

    async def get_version(self, _agent_id, version):
        return next((v for v in self.versions if v.version == version), None)

    async def list_versions(self, _agent_id, status=None):
        return [v for v in self.versions if status is None or v.status == status]


@pytest.mark.asyncio
async def test_publish_draft_version_updates_lifecycle_only():
    session = FakeSession()
    service = AgentRegistryService.__new__(AgentRegistryService)
    service._session = session
    agent = SimpleNamespace(id=uuid4(), slug="demo", status="draft")
    version = SimpleNamespace(version="1.0.0", status="draft", published_at=None)
    service._repository = FakeRepository(agent, [version])

    result = await service.publish_version("demo", "1.0.0")

    assert result.status == "published"
    assert result.published_at is not None
    assert agent.status == "published"
    assert session.commits == 1


@pytest.mark.asyncio
async def test_cannot_deprecate_draft_agent():
    service = AgentRegistryService.__new__(AgentRegistryService)
    service._session = FakeSession()
    service._repository = FakeRepository(
        SimpleNamespace(id=uuid4(), slug="demo", status="draft"), []
    )
    with pytest.raises(InvalidAgentLifecycleTransitionError):
        await service.deprecate_agent("demo")


@pytest.mark.asyncio
async def test_archive_requires_deprecated_agent():
    service = AgentRegistryService.__new__(AgentRegistryService)
    service._session = FakeSession()
    service._repository = FakeRepository(
        SimpleNamespace(id=uuid4(), slug="demo", status="published"), []
    )
    with pytest.raises(InvalidAgentLifecycleTransitionError):
        await service.archive_agent("demo")
