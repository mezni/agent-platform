# REG-06 — Agent lifecycle management

## Objective

Flatten `agent_registry` to match the flat structure already used by `identity`,
and add controlled publish, deprecate, and archive operations.

## Module structure

```text
modules/
├── identity/
│   ├── models.py
│   ├── router.py
│   ├── schemas.py
│   ├── security.py
│   └── service.py
└── agent_registry/
    ├── definition.py
    ├── enums.py
    ├── errors.py
    ├── import_yaml.py
    ├── models.py
    ├── repository.py
    ├── router.py
    ├── schemas.py
    ├── service.py
    ├── yaml_importer.py
    └── yaml_loader.py
```

## Lifecycle rules

Agent transitions: `draft -> published -> deprecated -> archived`.

- Publishing a draft version sets its version status to `published`, stamps
  `published_at`, and sets the agent status to `published`.
- Only draft versions can be published.
- Archived agents cannot publish new versions.
- Only published agents can be deprecated.
- Only deprecated agents can be archived.
- Archiving an agent archives its versions.
- Definition snapshots and SHA-256 hashes are not changed by lifecycle actions.

## API

All operations require the existing authenticated-user JWT.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/agents/{slug}/versions/{version}/publish` | Publish a draft version |
| POST | `/api/v1/agents/{slug}/deprecate` | Deprecate a published agent |
| POST | `/api/v1/agents/{slug}/archive` | Archive a deprecated agent |

Lifecycle conflicts return HTTP `409`; missing agents or versions return `404`.

## Example

```bash
curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/agents/code-review/versions/1.0.0/publish

curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/agents/code-review/deprecate

curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/agents/code-review/archive
```

No migration is required: REG-02 already introduced lifecycle status columns
and the `published_at` timestamp.
