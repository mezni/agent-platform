# REG-02 — PostgreSQL persistence and Alembic migration

## Goal

REG-02 adds the persistence foundation for the Agent Registry. It stores a stable agent identity separately from immutable version snapshots. It does not yet add registration/discovery HTTP endpoints or Portal screens.

## Data model

### `agents`

One row per logical agent:

- `id`: internal UUID primary key.
- `slug`: stable kebab-case identifier, unique across the platform.
- `name`, `description`, `category`: catalog metadata.
- `owner`: owning team or platform group identifier from the YAML metadata.
- `status`: `draft`, `published`, `deprecated`, or `archived`.
- `created_by`: optional reference to the local user who registered it.
- `created_at`, `updated_at`: UTC-aware database timestamps.

### `agent_versions`

One row per version of an agent:

- `id`: UUID primary key.
- `agent_id`: owning agent.
- `version`: Semantic Version string, unique within the agent.
- `status`: `draft`, `published`, `deprecated`, or `archived`.
- `definition`: complete validated YAML definition serialized as PostgreSQL JSONB.
- `definition_sha256`: SHA-256 digest of the canonical serialized definition.
- `created_by`, `created_at`, `published_at`: audit metadata.

The database enforces uniqueness of `(agent_id, version)`. A PostgreSQL trigger prevents changing the identity, version, definition, or digest after a version has reached `published` status. Lifecycle status and publication metadata can still be changed by later lifecycle operations.

## Why JSONB when source definitions are YAML?

YAML remains the developer-facing source format in Git. Pydantic validates it and converts it into a typed model. PostgreSQL stores the normalized representation as JSONB because it supports structured querying, indexing, and straightforward API serialization. The original YAML file remains the source-controlled authoring artifact; the stored definition is the validated snapshot used by the platform.

## Migration

Revision `0003_agent_registry` follows `0002_identity` and creates both tables, constraints, indexes, and the published-version immutability trigger.

Run from repository root:

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
```

Check the revision:

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini current
```

Expected revision: `0003_agent_registry`.

Inspect tables:

```bash
docker compose exec postgres psql -U agent_platform -d agent_platform -c '\\dt'
```

## Tests

```bash
uv run --project apps/api pytest apps/api/tests/modules/agent_registry -v
uv run --project apps/api ruff check apps/api
```

The tests validate SQLAlchemy metadata registration, uniqueness constraints, and JSONB usage. Applying the migration requires PostgreSQL.

## Scope boundary

Included: SQLAlchemy persistence models, repository query primitives, Alembic migration, indexes, constraints, docs, and tests.

Not included yet: registry application use cases, REST endpoints, YAML import workflow, Portal catalogue, MCP tools, agent execution, and runtime deployment.
