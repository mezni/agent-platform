# Build Plan

## Increment 01 — Project foundation

- [x] Initialize `agent-platform` monorepo.
- [x] Add FastAPI API and `/health`.
- [x] Add empty React portal shell.
- [x] Add dark navy sidebar and light workspace canvas.
- [x] Add API and portal tests.
- [x] Add initial documentation.
- [x] Add Docker Compose development startup.

## REG-08 — Audit foundation

- [x] Define immutable audit event domain contracts.
- [x] Persist audit events in PostgreSQL.
- [x] Add metadata redaction and audit application service.
- [x] Add permission-protected audit query API.
- [x] Emit events for identity, registry lifecycle and execution operations.
- [x] Add tests and operational documentation.

## REG-09 — Agent execution foundation

- [x] Define execution and trace domain contracts.
- [x] Persist executions and trace events.
- [x] Add execution lifecycle service and runtime protocol.
- [x] Add deterministic demo runtime adapter.
- [x] Add execution create/list/detail APIs.
- [x] Correlate execution traces and audit events.
- [x] Add tests and documentation.

## Follow-up work

The current runtime is synchronous and in-process. Production execution requires an isolated worker/container, a queue, timeouts, resource limits, secret injection and network policy. A transactional outbox should also be added so audit events cannot be lost after business state has committed. See `docs/REG-08-REG-09-delivery.md` for the precise scope boundary.
