# Agent Platform

Initial monorepo foundation for the enterprise agent platform.

## Current scope

- FastAPI API with `GET /health`.
- React + TypeScript + Vite portal shell.
- Dark navy sidebar and light workspace canvas.
- API and portal tests.
- Docker Compose local startup.
- Architecture and development documentation in `docs/`.

The portal's workspace area is intentionally empty. Navigation entries are visual placeholders and do not represent implemented features.

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- Node.js 22+ and npm
- Docker (optional)

## Local installation

```bash
cp .env.example .env
uv sync
cd apps/portal
npm install
cd ../..
```

## Run locally

Terminal 1 — API:

```bash
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

Terminal 2 — portal:

```bash
cd apps/portal
npm run dev
```

URLs:

- Portal: http://localhost:5173
- API health: http://localhost:8000/health
- OpenAPI: http://localhost:8000/docs

## Tests and quality checks

```bash
uv run --project apps/api pytest apps/api/tests
uv run --project apps/api ruff check apps/api
cd apps/portal
npm test
npm run typecheck
npm run build
```

## Docker

```bash
docker compose up --build
```

- Portal: http://localhost:5173
- API: http://localhost:8000/health

## Git

```bash
git init
git switch -c feature/01-project-foundation
git add .
git commit -m "feat(platform): initialize API and portal shell"
```
