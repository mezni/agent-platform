FROM ghcr.io/astral-sh/uv:0.9.18 AS uv

FROM python:3.12-slim
COPY --from=uv /uv /uvx /bin/
WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

COPY apps/api/pyproject.toml ./pyproject.toml
COPY apps/api/src ./src
COPY apps/api/migrations ./migrations
COPY apps/api/alembic.ini ./alembic.ini

RUN uv sync --no-dev --no-editable

EXPOSE 8000
CMD [".venv/bin/uvicorn", "agent_platform.main:app", "--host", "0.0.0.0", "--port", "8000"]
