# Initial architecture

## Applications

- `apps/api`: FastAPI HTTP API and application composition root.
- `apps/portal`: React + TypeScript workspace shell.
- `database`: database role, RLS and development seed placeholders.

## Backend boundaries

- `main.py` composes the HTTP application and lifecycle.
- `settings.py` owns typed environment configuration.
- `infrastructure/database` owns SQLAlchemy engine, declarative metadata and sessions.
- Future business modules belong under `agent_platform/modules/<module>` and should expose services rather than repositories across module boundaries.

## Database foundation

PostgreSQL is the development database. SQLAlchemy 2 asynchronous sessions use `asyncpg`. Alembic owns schema versioning. No business tables are created in this increment.

## Portal

The portal starts with a dark navy sidebar and a light workspace. The workspace content area is intentionally empty for incremental feature delivery.
