# Testing and quality

## API tests

```bash
uv run --project apps/api pytest apps/api/tests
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

The initial migration is expected to leave the database without application tables, apart from Alembic's version table.
