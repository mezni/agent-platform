# Agent Registry

| Increment | Scope | Document |
|---|---|---|
| REG-01 | Domain model and strict YAML contracts | [REG-01](REG-01-domain-model.md) |
| REG-02 | PostgreSQL persistence and version models | [REG-02](REG-02-persistence.md) |
| REG-03 | Repository and application service | [REG-03](REG-03-application-service.md) |
| REG-04 | Import definitions from YAML files | [REG-04](REG-04-yaml-registration.md) |
| REG-05 | Authenticated REST API and discovery | [REG-05](REG-05-rest-api-discovery.md) |

The YAML file is the authoring contract. Validated definitions are persisted as JSONB snapshots. Published versions are immutable and are the only versions exposed by discovery endpoints.

- [REG-06 — Lifecycle management](REG-06-lifecycle-management.md)
