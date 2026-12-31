# Agent Platform

Enterprise platform for defining, publishing, executing and monitoring enterprise agents.

## Stack

- API: Python 3.12, FastAPI, Pydantic Settings
- Data: PostgreSQL 16, SQLAlchemy 2 async, Alembic
- Python dependency management: uv
- Portal: React 19, TypeScript, Vite, Lucide
- MCP: Python MCP SDK, Streamable HTTP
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

## Run MCP Gateway

```bash
uv run --project apps/mcp-gateway uvicorn agent_platform_mcp.server:app --reload --app-dir apps/mcp-gateway/src --port 8001
```

MCP endpoint: http://localhost:8001/mcp

## Identity demo

1. Open the portal and create a local account.
2. Generate a personal API key from the API keys page.
3. Configure VS Code using [`docs/identity/vscode-integration.md`](docs/identity/vscode-integration.md).
4. Invoke `list_agents` from the Agent Platform MCP server.

The API and gateway must use the same `INTERNAL_SERVICE_SECRET`. Replace all development secrets before sharing the environment.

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

## Agent Registry

REG-01 introduces the YAML agent-definition contract and Pydantic validation. REG-02 adds PostgreSQL persistence for agents and immutable version snapshots. See [docs/agent-registry](docs/agent-registry/README.md) and the example at [agents/code-review/agent.yaml](agents/code-review/agent.yaml).

## Agent Registry — REG-03

REG-03 adds the application service and repository queries for registering agents, adding immutable version snapshots, and retrieving catalogue entries. See `docs/agent-registry/REG-03-application-service.md`.

## Import agent definitions (REG-04)

After PostgreSQL is running and Alembic migrations are applied, import the YAML definitions under `agents/`:

```bash
uv run --project apps/api python -m agent_platform.modules.agent_registry.application.import_yaml
```

See [REG-04 documentation](docs/agent-registry/REG-04-yaml-registration.md) for import and idempotency rules.


## Agent Registry REST API (REG-05)

Authenticated discovery endpoints are available under `/api/v1/agents`. See [REG-05 documentation](docs/agent-registry/REG-05-rest-api-discovery.md). Only published agents and versions are returned.

## Agent Registry — REG-06

The Agent Registry now follows the flat module layout used by Identity. REG-06
adds publish, deprecate, and archive lifecycle operations. See
`docs/agent-registry/REG-06-lifecycle-management.md`.

## RBAC and audit foundation

The API enforces current database-backed roles on protected Agent Registry and Identity operations. New users receive the `developer` role. See [RBAC overview](docs/security/rbac-overview.md) and [role management](docs/security/role-management.md).

REG-08 adds audit event persistence, metadata redaction, an audit query API, and event emission for identity, registry lifecycle and execution operations. REG-09 adds persisted execution lifecycle and trace APIs with a deterministic demo runtime. See [REG-08 and REG-09 delivery guide](docs/REG-08-REG-09-delivery.md).

## Agent execution foundation (REG-09)

Start an execution of a published agent with `POST /api/v1/executions` (requires `agent:execute`), list your own executions with `GET /api/v1/executions`, and retrieve the execution plus trace with `GET /api/v1/executions/{execution_id}`. The current `DemoRuntime` is deterministic and does not execute the Python entrypoint in an agent definition.
