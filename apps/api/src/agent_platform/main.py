from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.infrastructure.database.session import dispose_engine
from agent_platform.modules.agent_registry.router import (
    router as agent_registry_router,
)
from agent_platform.modules.audit.router import router as audit_router
from agent_platform.modules.execution.router import router as execution_router
from agent_platform.modules.identity.router import router as identity_router
from agent_platform.settings import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await dispose_engine()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise Agent Platform API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
async def health() -> dict[str, str]:
    """Application liveness endpoint; it does not probe database readiness."""
    return {
        "status": "healthy",
        "service": "agent-platform-api",
        "timestamp": datetime.now(UTC).isoformat(),
    }


app.include_router(identity_router, prefix="/api/v1")
app.include_router(agent_registry_router, prefix="/api/v1")
app.include_router(audit_router, prefix="/api/v1")
app.include_router(execution_router, prefix="/api/v1")
