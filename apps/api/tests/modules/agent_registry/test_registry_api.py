from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from agent_platform.infrastructure.database.session import get_session
from agent_platform.main import app
from agent_platform.modules.agent_registry.router import get_registry_service
from agent_platform.modules.identity.dependencies import current_user

NOW = datetime.now(UTC)
AGENT_ID = uuid4()


class FakeRegistryService:
    async def list_agents(self, **kwargs):
        assert kwargs["status"] == "published"
        agent = SimpleNamespace(
            id=AGENT_ID,
            slug="code-review",
            name="Code Review Agent",
            description="Reviews source code for quality and security issues.",
            category="software-engineering",
            owner="platform-team",
            status="published",
            created_at=NOW,
            updated_at=NOW,
        )
        return [agent], 1

    async def get_published_agent(self, slug):
        assert slug == "code-review"
        agent = SimpleNamespace(
            id=AGENT_ID,
            slug=slug,
            name="Code Review Agent",
            description="Reviews source code for quality and security issues.",
            category="software-engineering",
            owner="platform-team",
            status="published",
            created_at=NOW,
            updated_at=NOW,
        )
        version = SimpleNamespace(
            id=uuid4(),
            version="1.0.0",
            status="published",
            definition={
                "capabilities": ["code-review", "security-analysis"],
                "metadata": {"tags": ["code", "quality"]},
            },
            definition_sha256="a" * 64,
            published_at=NOW,
            created_at=NOW,
        )
        return agent, version

    async def list_published_versions(self, slug):
        _, version = await self.get_published_agent(slug)
        return [version]

    async def get_published_version(self, slug, version):
        _, record = await self.get_published_agent(slug)
        assert version == record.version
        return record


class FakeRoleSession:
    async def scalars(self, statement):
        return SimpleNamespace(all=lambda: ["developer"])


def _authenticated_client() -> TestClient:
    app.dependency_overrides[get_registry_service] = lambda: FakeRegistryService()
    app.dependency_overrides[get_session] = lambda: FakeRoleSession()
    app.dependency_overrides[current_user] = lambda: SimpleNamespace(
        id=uuid4(), email="developer@example.com", display_name="Developer", is_active=True
    )
    return TestClient(app)


def test_discover_agents_returns_published_catalog_items():
    with _authenticated_client() as client:
        response = client.get("/api/v1/agents?search=code&page=1&page_size=10")

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1
    assert payload["items"][0]["slug"] == "code-review"
    assert payload["items"][0]["latest_version"] == "1.0.0"

    app.dependency_overrides.clear()


def test_get_agent_returns_definition_snapshot():
    with _authenticated_client() as client:
        response = client.get("/api/v1/agents/code-review")

    assert response.status_code == 200
    assert response.json()["definition_sha256"] == "a" * 64
    assert response.json()["definition"]["capabilities"] == [
        "code-review",
        "security-analysis",
    ]

    app.dependency_overrides.clear()


def test_registry_requires_authenticated_user():
    app.dependency_overrides[get_registry_service] = lambda: FakeRegistryService()
    app.dependency_overrides[get_session] = lambda: FakeRoleSession()
    app.dependency_overrides.pop(current_user, None)
    with TestClient(app) as client:
        response = client.get("/api/v1/agents")
    assert response.status_code == 401
    app.dependency_overrides.clear()
