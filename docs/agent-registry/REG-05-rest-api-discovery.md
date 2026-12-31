# REG-05 — Agent Registry REST API & Discovery

## Objective

Expose the persisted Agent Registry through authenticated, read-only REST endpoints. This increment enables the Portal and trusted platform clients to discover published agents and inspect immutable published version snapshots.

## Endpoints

All endpoints are under `/api/v1` and require an authenticated platform user (Bearer access token).

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/agents` | Search and paginate published agents |
| GET | `/agents/{slug}` | Get an agent and its latest published definition |
| GET | `/agents/{slug}/versions` | List published versions |
| GET | `/agents/{slug}/versions/{version}` | Get one published version snapshot |

`GET /agents` supports `search`, `category`, `capability`, `page`, and `page_size` (maximum 100).

## Visibility and authorization

- Unauthenticated requests receive HTTP 401.
- Draft, archived, and unpublished versions are not exposed by discovery endpoints.
- In this increment, all authenticated users can discover all published agents. Team-scoped visibility and fine-grained `agent:discover` / `agent:invoke` authorization are intentionally deferred until the Policy/Authorization increment.
- The API is read-only in REG-05. Registration continues through the controlled YAML import path; publication lifecycle is introduced separately.

## Example

```bash
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  'http://localhost:8000/api/v1/agents?category=software-engineering&page=1&page_size=20'
```

## Response behavior

Catalog responses contain stable agent identity, owner, category, latest published version, capabilities, and tags. Detail and version responses include the canonical JSON definition and its SHA-256 digest. The YAML source remains the authoring format; the API representation is JSON.

## Notes

- No database migration is required; REG-05 uses the REG-02 schema.
- The current query implementation uses PostgreSQL JSONB containment for capability filtering.
- Discovery is intentionally restricted to published records. The sample `agents/code-review/agent.yaml` is initially `draft`; it will not appear until a published definition is imported by the lifecycle workflow.
