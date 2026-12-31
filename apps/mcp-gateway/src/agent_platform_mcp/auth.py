from dataclasses import dataclass

import httpx
from starlette.responses import JSONResponse


@dataclass(frozen=True)
class Principal:
    user_id: str
    email: str
    display_name: str


class ApiKeyAuthMiddleware:
    """Validate MCP bearer credentials against the platform API on every request."""

    def __init__(self, app, api_url: str, internal_secret: str) -> None:
        self.app = app
        self.api_url = api_url.rstrip("/")
        self.internal_secret = internal_secret

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {k.lower(): v for k, v in scope.get("headers", [])}
        authorization = headers.get(b"authorization", b"").decode()
        scheme, _, raw_key = authorization.partition(" ")
        if scheme.lower() != "bearer" or not raw_key:
            response = JSONResponse(
                {"detail": "Bearer API key required"}, status_code=401
            )
            await response(scope, receive, send)
            return
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                result = await client.post(
                    f"{self.api_url}/api/v1/identity/internal/auth/verify-api-key",
                    json={"api_key": raw_key},
                    headers={"X-Internal-Secret": self.internal_secret},
                )
            if result.status_code != 200:
                response = JSONResponse({"detail": "Invalid API key"}, status_code=401)
                await response(scope, receive, send)
                return
            principal = result.json()
        except httpx.HTTPError:
            response = JSONResponse(
                {"detail": "Identity service unavailable"}, status_code=503
            )
            await response(scope, receive, send)
            return
        scope.setdefault("state", {})["principal"] = principal
        await self.app(scope, receive, send)
