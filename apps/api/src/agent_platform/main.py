from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.settings import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Initialize shared application resources here in a future increment.
    yield
    # Close shared application resources here.


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise Agent Platform API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"], summary="API health check")
async def health() -> dict[str, str]:
    return {
        "status": "healthy",
        "service": "agent-platform-api",
        "timestamp": datetime.now(UTC).isoformat(),
    }
