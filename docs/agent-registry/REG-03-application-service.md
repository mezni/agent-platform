# REG-03 — Repository & Application Service

## Objective

REG-03 introduces the application use cases over the REG-02 PostgreSQL models. It does not add HTTP routes or portal screens; those belong to later increments.

## Implemented use cases

- `register_agent(definition)`: creates the stable agent record and its first version snapshot.
- `create_version(slug, definition)`: adds a new version to an existing agent. The definition ID must match the registered slug.
- `get_agent(slug)` and `list_agents(status=...)`: retrieve catalogue entries.
- `get_version(slug, version)`: retrieve one immutable definition snapshot.

## Transaction ownership

`AgentRegistryService` owns commit/rollback boundaries. Repository methods only query, add and flush. This keeps transaction decisions in the application layer.

## Version snapshot integrity

The validated Pydantic definition is serialized in JSON mode, canonicalized using sorted keys and compact separators, then hashed with SHA-256. The JSON-compatible snapshot is stored in PostgreSQL JSONB, and its digest is stored in `definition_sha256`.

The digest provides integrity/change detection; it is not a digital signature and does not establish publisher identity.

## Duplicate handling

The service checks for an existing agent slug or version before writing and also handles database uniqueness races through `IntegrityError`. Failed writes are rolled back.

## Example usage

```python
from agent_platform.modules.agent_registry.application.service import (
    AgentRegistryService,
)
from agent_platform.modules.agent_registry.application.yaml_loader import (
    load_agent_yaml,
)


async def register(session):
    definition = load_agent_yaml("agents/code-review/agent.yaml")
    service = AgentRegistryService(session)
    return await service.register_agent(definition)
```

## Not included

- REST endpoints and HTTP error mapping.
- Agent publication workflow and approval policies.
- File-system watcher or Git-based synchronization.
- Authorization policy integration.
- Runtime execution.

## Verification

```bash
uv run --project apps/api pytest apps/api/tests/modules/agent_registry -v
uv run --project apps/api ruff check apps/api/src/agent_platform/modules/agent_registry apps/api/tests/modules/agent_registry
```
