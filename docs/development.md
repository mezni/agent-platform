# Development

## Requirements

- Python 3.12+
- `uv`
- Node.js 22+ and npm
- Docker Engine and Docker Compose plugin (for PostgreSQL)

## Setup

```bash
cp .env.example .env
uv sync
cd apps/portal && npm install && cd ../..
```

## Run API

```bash
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

API docs: http://localhost:8000/docs

## Run portal

```bash
cd apps/portal
npm run dev
```

Portal: http://localhost:5173

## Start PostgreSQL

```bash
docker compose up -d postgres
```

## Apply migrations

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
```
