from agent_platform_mcp.auth import ApiKeyAuthMiddleware


def test_auth_middleware_is_constructible() -> None:
    async def app(scope, receive, send):
        return None

    middleware = ApiKeyAuthMiddleware(app, "http://localhost:8000", "test-secret")
    assert middleware.api_url == "http://localhost:8000"
