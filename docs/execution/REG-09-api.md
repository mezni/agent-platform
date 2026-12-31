# REG-09 API and validation

## Required database migration

```bash
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
```

## Start API

```bash
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

## Run tests and checks

```bash
uv run --project apps/api pytest apps/api/tests -v
uv run --project apps/api ruff check apps/api
uv run --project apps/api ruff format --check apps/api
```

## Example response

The execution response includes `id`, `agent_slug`, `agent_version`, `status`, `output_data`, `error_code`, `error_message`, `requested_by`, `correlation_id`, and lifecycle timestamps. The detail endpoint also includes ordered trace events.

The demo runtime returns accepted status and input field names only; it does not return or persist the submitted input values as output.
