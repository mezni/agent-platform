# REG-04 — Agent Registration from YAML Files

## Goal

Load declarative `agent.yaml` files from the repository, validate them using the REG-01 Pydantic contract, and persist definitions and immutable version snapshots through the REG-03 application service.

## Directory convention

```text
agents/
├── code-review/
│   └── agent.yaml
├── security/
│   └── agent.yaml
└── python-api/
    └── agent.yaml
```

The importer recursively discovers files named exactly `agent.yaml`. Each definition's `id` is the stable registry slug; it does not derive identity from the directory name.

## Run

From the repository root, after PostgreSQL is running and migrations have been applied:

```bash
uv run --project apps/api python -m agent_platform.modules.agent_registry.application.import_yaml
```

To import from another directory:

```bash
uv run --project apps/api python -m agent_platform.modules.agent_registry.application.import_yaml \
  --directory ./path/to/agent-definitions
```

## Import semantics

- A new agent is registered with its first version.
- A new version for an existing agent is stored as a new immutable snapshot.
- An identical existing version is reported as unchanged (idempotent import).
- A changed definition using an already existing version is rejected. Increment the semantic version instead.
- Invalid YAML, invalid Pydantic contracts, duplicate agent IDs in one import batch, and persistence failures are reported per file.
- The command exits with status `0` if all files succeed, otherwise `1`.

## Safety and boundaries

- Parsing uses the existing `yaml.SafeLoader`-based loader and rejects duplicate YAML mapping keys.
- YAML is data only: the importer never imports or executes the declared runtime entrypoint or hook handlers.
- This step does not publish agents or execute them.
- No database migration is introduced; REG-04 uses REG-02 tables and REG-03 services.
- `created_by` remains unset for this local repository import command. A future authenticated API workflow will provide the acting user's ID.

## Tests

```bash
uv run --project apps/api pytest apps/api/tests/modules/agent_registry/test_yaml_importer.py -v
```
