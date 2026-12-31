# Architecture — Initial Foundation

## Scope

This increment establishes the monorepo, an HTTP API and a portal shell. It deliberately does not introduce persistence, identity, agent execution, messaging or cloud infrastructure.

## Applications

### API (`apps/api`)

- FastAPI application entry point.
- Typed configuration through Pydantic Settings.
- CORS configuration sourced from environment settings.
- `GET /health` for process-level application availability.
- Pytest and Ruff quality checks.

The health endpoint does not yet verify dependencies such as PostgreSQL, queues or external services.

### Portal (`apps/portal`)

- React and TypeScript application.
- Persistent dark navy navigation sidebar.
- Light workspace canvas.
- Responsive compact sidebar behavior on narrow screens.
- Navigation items are placeholders; no feature routes are implemented.

## Architectural direction

The target architecture is a modular monolith for the control-plane API, with separate worker, publisher and MCP gateway applications introduced in later increments. Domain modules will expose services as their application boundary; repositories will remain private to their owning module.

## Current exclusions

- Database and migrations.
- Authentication, authorization and tenant isolation.
- Agent manifests and registry.
- Worker runtime and sandbox.
- Approvals, policies, audit and event streaming.
- Production deployment and observability.
