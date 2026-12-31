# Agent Platform

Enterprise platform for defining, publishing, executing and monitoring enterprise agents.

## Stack

- API: Python 3.12, FastAPI, Pydantic Settings
- Data: PostgreSQL 16, SQLAlchemy 2 async, Alembic
- Python dependency management: uv
- Portal: React 19, TypeScript, Vite, Lucide
- Containers: Docker Compose

## Prerequisites

- Python 3.12+
- uv
- Node.js 22+ and npm
- Docker Compose (optional, required for local PostgreSQL)

## Setup

```bash
cp .env.example .env
uv sync
cd apps/portal && npm install && cd ../..
```

## Start database

```bash
docker compose up -d postgres
```

## Apply migrations

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
```

## Run API

```bash
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

- API: http://localhost:8000
- Health: http://localhost:8000/health
- Swagger: http://localhost:8000/docs

## Run portal

```bash
cd apps/portal
npm run dev
```

Portal: http://localhost:5173

## Tests

```bash
uv run --project apps/api pytest apps/api/tests
uv run --project apps/api ruff check apps/api
cd apps/portal && npm run typecheck && npm run build
```

## Docker

```bash
docker compose up --build
```

## Documentation

See [`docs/README.md`](docs/README.md).
