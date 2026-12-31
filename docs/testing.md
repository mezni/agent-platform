# Testing Strategy — Initial Foundation

## API

Tests live in `apps/api/tests`. `TestClient` exercises the FastAPI application without starting a network server.

Run:

```bash
uv run --project apps/api pytest apps/api/tests
uv run --project apps/api ruff check apps/api
```

The health test verifies the HTTP status, status field, service identifier and timestamp presence.

## Portal

Tests live beside the React application in `apps/portal/src/app`. Vitest, jsdom and React Testing Library verify the rendered application shell.

Run:

```bash
cd apps/portal
npm test
npm run typecheck
npm run build
```

The shell test checks that the navigation landmark, brand, overview item and workspace content region render.

## Future test layers

As capabilities are added, introduce contract, integration, architecture, security and end-to-end tests. Tests should validate tenant isolation, authorization boundaries and cross-application contract compatibility when those capabilities exist.
