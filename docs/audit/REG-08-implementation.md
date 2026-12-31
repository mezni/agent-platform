# REG-08 — Audit foundation

## Delivered increments

- **08.1 Domain:** immutable `AuditEvent` and event enums.
- **08.2 Persistence:** PostgreSQL `audit_events`, SQLAlchemy model and repository.
- **08.3 Service:** `AuditService.record()` and filtered query service. Metadata redacts common credential fields and bounds depth, collection size and string length.
- **08.4 API:** `GET /api/v1/audit/events`, protected by `audit:read`, with filters and offset pagination.
- **08.5–08.6 integration:** execution lifecycle emits audit events. Identity and registry lifecycle write-side integration remains a follow-up; do not claim those modules are fully instrumented yet.
- **08.7 tests/docs:** focused tests and this guide.

## Query example

```http
GET /api/v1/audit/events?category=agent_execution&outcome=success&limit=25
Authorization: Bearer <access-token>
```

Available filters: `actor_id`, `event_type`, `category`, `outcome`, `resource_type`, `resource_id`, `execution_id`, `correlation_id`, `occurred_from`, `occurred_to`, `offset`, `limit`.

## Security

Never put credentials, access tokens, API keys, secrets, or raw sensitive prompts in event metadata. The service redacts common sensitive key names, but callers remain responsible for data minimization. Application repository exposes append operations only; database owners can still modify rows unless database permissions or triggers enforce append-only behavior.

## Operational note

`AuditService.record()` commits its own transaction. If an audit write must be atomic with a business operation, call the repository within that business transaction rather than the committing service. The current execution service writes its execution state and corresponding audit event in the same final transaction.

Identity registration/login success and role assignment/revocation emit audit events. Agent Registry publish, deprecate and archive endpoints also emit events. These integrations currently append the audit row after the underlying business service commits; they are not a transactional outbox and an audit database failure can therefore occur after the business operation has succeeded. A future outbox increment should close this reliability gap.
