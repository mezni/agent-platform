# REG-08 and REG-09 delivery guide

This delivery extends the supplied cleaned baseline with audit query/service capabilities and a first agent execution foundation.

## Increments included

| Increment | Scope | Main artifacts |
|---|---|---|
| REG-08.3 | Audit application service | `modules/audit/service.py` |
| REG-08.4 | Audit query API | `modules/audit/router.py` |
| REG-08.5–08.6 | Identity, registry and execution audit integration | `modules/execution/service.py` |
| REG-08.7 | Audit tests/docs | `tests/modules/audit`, `docs/audit` |
| REG-09.1 | Execution domain | `modules/execution/domain.py`, `enums.py` |
| REG-09.2 | Execution persistence | `models.py`, migration `0006_agent_executions.py` |
| REG-09.3 | Execution lifecycle service | `service.py`, `repository.py` |
| REG-09.4 | Runtime abstraction | `runtime.py` |
| REG-09.5 | Execution REST API | `router.py`, `schemas.py` |
| REG-09.6 | Trace/audit correlation | `execution_id`, `correlation_id` |
| REG-09.7 | Tests/docs | `tests/modules/execution`, `docs/execution` |

## Install and run

```bash
uv sync
docker compose up -d postgres
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
uv run --project apps/api pytest apps/api/tests -v
uv run --project apps/api ruff check apps/api
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

## Important scope boundary

This is a synchronous execution foundation using a safe demo runtime. It is not yet an isolated Python execution platform, distributed worker system, MCP invocation implementation, or streaming trace service. Those require separate security and infrastructure increments.
