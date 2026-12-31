# Testing and quality

## API tests

```bash
uv run --project apps/api pytest apps/api/tests -v
uv run --project apps/api ruff check apps/api
```

## Portal checks

```bash
cd apps/portal
npm run typecheck
npm run build
```

## Database migration validation

With PostgreSQL running:

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
uv run --project apps/api alembic -c apps/api/alembic.ini current
uv run --project apps/api alembic -c apps/api/alembic.ini downgrade base
```

The current migration head creates the application tables described in [database documentation](database.md). Avoid `downgrade base` against a database containing data unless a destructive reset is intentional.

## Focused module tests

```bash
uv run --project apps/api pytest apps/api/tests/modules/identity -v
uv run --project apps/api pytest apps/api/tests/modules/agent_registry -v
uv run --project apps/api pytest apps/api/tests/modules/audit -v
```

Tests that exercise PostgreSQL persistence require the Compose PostgreSQL service and the API development dependencies.
