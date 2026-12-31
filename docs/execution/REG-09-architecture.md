# REG-09 — Agent execution foundation

## Delivered increments

- **09.1 Domain:** execution status, trace event and result contracts.
- **09.2 Persistence:** `agent_executions` and `agent_execution_trace_events` tables.
- **09.3 Service:** lifecycle orchestration with persisted queued/running and terminal states.
- **09.4 Runtime interface:** `AgentRuntime` protocol and deterministic `DemoRuntime` adapter.
- **09.5 API:** create, list and read execution endpoints.
- **09.6 Trace/audit correlation:** execution and trace IDs plus audit events correlated by `execution_id` and `correlation_id`.
- **09.7 Tests/docs:** runtime and domain tests, API contract notes and run instructions.

## API

### Start an execution

```http
POST /api/v1/executions
Authorization: Bearer <access-token>
Content-Type: application/json

{
  "agent": "code-review",
  "version": "1.0.0",
  "input": {"repository": "example/repository"}
}
```

Requires `agent:execute`. The default role mappings grant this permission to developers, publishers and platform administrators; auditors are read-only.

### List own executions

`GET /api/v1/executions?offset=0&limit=25`

### Read own execution and trace

`GET /api/v1/executions/{execution_id}`

Users can read their own executions. Cross-user execution visibility is not exposed in this increment.

## Runtime security boundary

`DemoRuntime` is a deterministic integration adapter. It does **not** dynamically import or execute `runtime.entrypoint` from an agent definition. Do not enable arbitrary Python agent code in the API process. A production Python runtime must execute in a separately isolated worker/container with resource limits, network policy, secrets injection, and per-agent permissions.

## Lifecycle

`queued -> running -> succeeded | failed`

The service commits the queued/running state before invoking the adapter, then commits the terminal state, trace and audit event. The current HTTP endpoint waits for the adapter to finish; long-running jobs, cancellation, retries and queue workers are intentionally deferred. Input is passed to the runtime adapter but stored in the execution record after common credential-key redaction. The runtime adapter currently runs in-process and is only a safe demo implementation; it must not be used to run untrusted agent code.
