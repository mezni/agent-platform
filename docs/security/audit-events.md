# Audit event persistence

## Purpose and separation from execution traces

Audit events answer who performed an action, what resource was affected, when it happened, and the outcome. Execution traces describe the internal steps of an agent run. They are separate records and can be correlated with `correlation_id` and `execution_id`.

## Domain event

`AuditEvent` is an immutable dataclass containing event type, category, outcome, actor, resource, severity, timestamp, correlation identifiers, source, IP address, and metadata. Metadata is defensively copied and exposed as a read-only mapping.

## Persistence

`AuditEventModel` maps to PostgreSQL `audit_events`. Metadata is stored as JSONB. Actor IDs intentionally have no foreign key to `users`, so historical records can survive user deletion.

`AuditRepository.add()` inserts and flushes; it never commits. The caller owns the transaction. Read methods support actor, resource, and correlation lookups and cap requested result sizes.

## Security and retention

- Never write passwords, bearer tokens, API keys, secrets, or full sensitive request bodies to audit metadata.
- Restrict database access to the audit table.
- The repository has no update/delete methods, but that is not database-level immutability. Production hardening should add database permissions or triggers and a documented retention/archival policy.
- Audit events are not yet automatically emitted by identity or registry workflows, and there is no audit read API in this increment. Those are subsequent integration steps.
