from fastapi.testclient import TestClient

from agent_platform.main import app


def test_health_returns_healthy_status() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert body["service"] == "agent-platform-api"
    assert "timestamp" in body
