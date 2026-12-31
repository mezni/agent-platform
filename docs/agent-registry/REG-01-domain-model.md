# REG-01 — Agent Registry Domain Model and YAML Contracts

**Status:** implemented as the first Registry foundation increment  
**Scope:** declarative contract, YAML parsing, and validation only.

## Goals

REG-01 establishes a stable contract for describing an agent independently of its runtime implementation. Each agent has one `agent.yaml` file. The API parses YAML safely and validates it with Pydantic v2 before the definition can be used by later Registry application services.

## Canonical flow

```text
agents/<agent-id>/agent.yaml
        |
        v
Safe YAML parser (duplicate keys rejected)
        |
        v
Pydantic AgentDefinition (strict, extra fields rejected)
        |
        v
Canonical Python model
        |
        +--> future Registry persistence/API/MCP discovery
```

YAML is the authoring format. It is not the API wire format and is not executed. API contracts remain JSON-compatible and PostgreSQL can store the validated definition as JSONB in a later increment.

## Definition sections

| Section | Purpose |
|---|---|
| `schema_version` | Version of the agent-definition contract |
| `id`, `name`, `description` | Stable identity and human-readable information |
| `version` | Semantic Versioning version of this agent definition |
| `category`, `status` | Classification and lifecycle state |
| `metadata` | Owner, team, tags and documentation reference |
| `capabilities` | Discoverable capabilities |
| `runtime` | Runtime type and implementation entrypoint reference |
| `input_schema`, `output_schema` | JSON Schema contracts for invocation |
| `permissions` | Required platform permissions and sensitivity flag |
| `hooks` | Declarative hook event-to-handler references |
| `knowledge` | Declarative knowledge-source references |

## Validation rules

- Unknown fields are rejected (`extra="forbid"`).
- Models are immutable after validation (`frozen=True`).
- Agent IDs, capability IDs and knowledge-source IDs use lowercase kebab-case.
- Agent versions follow Semantic Versioning.
- Runtime and hook entrypoints must use `module:symbol` notation.
- Permission identifiers use `namespace:action` notation.
- Duplicate YAML mapping keys are rejected.
- YAML is loaded with `yaml.SafeLoader` semantics; custom Python object construction is not enabled.
- YAML content is data only. No code, shell command, or hook is executed by the parser.

## Current limitations

This increment does not register definitions in PostgreSQL, expose REST endpoints, publish versions, load runtime code, or change MCP tools. Those concerns belong to subsequent Registry increments. `hooks` and `knowledge` are contract declarations only at this stage.

## Example

See [`agents/code-review/agent.yaml`](../../agents/code-review/agent.yaml).

## Local verification

From the repository root:

```bash
uv sync --all-packages
uv run --project apps/api pytest apps/api/tests/modules/agent_registry -q
uv run --project apps/api ruff check apps/api/src/agent_platform/modules/agent_registry apps/api/tests/modules/agent_registry
```
