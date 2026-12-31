import os

from mcp.server.fastmcp import FastMCP

from agent_platform_mcp.auth import ApiKeyAuthMiddleware

mcp = FastMCP("Agent Platform")


@mcp.tool()
async def list_agents() -> list[dict[str, str]]:
    """List agents currently available in the local demonstration catalog."""
    return [
        {
            "id": "code-review",
            "name": "Code Review Agent",
            "version": "0.1.0",
            "description": "Demonstration agent for reviewing source code.",
        }
    ]


@mcp.tool()
async def platform_status() -> dict[str, str]:
    """Return the MCP gateway service status."""
    return {"status": "available", "service": "agent-platform-mcp-gateway"}


api_url = os.getenv("AGENT_PLATFORM_API_URL", "http://localhost:8000")
internal_secret = os.getenv(
    "INTERNAL_SERVICE_SECRET", "development-internal-secret-change-me"
)
app = mcp.streamable_http_app()
app.add_middleware(
    ApiKeyAuthMiddleware, api_url=api_url, internal_secret=internal_secret
)
