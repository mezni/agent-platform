# Enterprise Agent Platform
## Increment 02 — Platform API
### Architecture and Technical Specification

| Field | Value |
|---|---|
| Project | Enterprise Agent Platform |
| Increment | 02 — Platform API |
| Version | 0.2.0 |
| Baseline | `01-baseline` |
| Working branch | `02-platform-api` |
| Status | Implementation specification |
| Architecture style | Local, synchronous, service-oriented architecture |
| Backend | Python, FastAPI |
| MCP Gateway | FastMCP |
| Agent communication | JSON over stdin/stdout |
| Platform communication | HTTP/JSON |
| Persistence | SQLite |
| Runtime | Local Python subprocess |
| Dependency management | uv |

---

# 1. Objective

## 1.1 Business objective

Establish the Platform API as the central entry point for agent discovery and execution.

The MCP Gateway must no longer communicate directly with agent implementations or internal platform services.

Instead, all MCP operations must be translated into HTTP requests to the Platform API.

The increment establishes a clear separation between:

- Developer interaction through GitHub Copilot in VS Code.
- MCP protocol integration.
- Platform capabilities exposed through FastAPI.
- Agent discovery and execution orchestration.
- Independent agent implementations.
- Execution persistence.

The objective is to introduce a centralized API without changing the behavior of the existing baseline demonstration.

## 1.2 Technical objective

Implement the following capabilities:

1. Introduce FastAPI as the central Platform API.
2. Expose a health endpoint.
3. Expose agent discovery through HTTP.
4. Expose agent invocation through HTTP.
5. Expose execution retrieval through HTTP.
6. Make the MCP Gateway communicate exclusively with the Platform API.
7. Preserve the existing service implementation.
8. Preserve independent Python subprocess execution.
9. Preserve SQLite execution persistence.
10. Preserve the existing CLI demonstration.
11. Validate the architecture through automated tests.

## 1.3 Scope

### In scope

- FastAPI application.
- HTTP endpoints.
- Pydantic request validation.
- MCP-to-HTTP communication.
- HTTP error mapping.
- HTTP client timeout and connection error handling.
- Existing service integration.
- Existing agent registry.
- Existing authorization behavior.
- Existing standards configuration.
- Existing subprocess execution.
- Existing SQLite persistence.
- Existing CLI.
- Automated API integration tests.

### Out of scope

The following capabilities are not part of this increment:

- Dynamic agent registration.
- Database-backed agent registry.
- PostgreSQL.
- Agent SDK.
- Dedicated Agent Executor service.
- Asynchronous execution.
- Execution queues.
- Distributed execution.
- Real authentication or OIDC.
- Enterprise RBAC.
- Multi-team authorization.
- Policy Engine.
- React Portal.
- Docker deployment.
- Azure deployment.
- Remote MCP transport.
- GitHub repository integration.
- Production-grade execution sandboxing.

---

# 2. Architecture overview

## 2.1 Architecture diagram

The following diagram represents the target architecture for this increment.

```mermaid
flowchart TD
    DEV["Developer"]
    COPILOT["GitHub Copilot<br/>VS Code"]
    MCP["MCP Gateway<br/>FastMCP / stdio"]
    API["Platform API<br/>FastAPI"]
    SERVICE["Platform Service"]
    REG["Agent Registry<br/>agents.json"]
    POLICY["Execution Policy"]
    STD["Standards Resolver<br/>rules.yaml"]
    EXEC["Agent Execution<br/>Python subprocess"]
    AGENT["Code Review Agent<br/>review.py"]
    DB[("SQLite<br/>Execution Audit")]
    CLI["Demo CLI"]

    DEV --> COPILOT
    COPILOT <-->|MCP tools| MCP

    MCP <-->|HTTP / JSON| API
    CLI <-->|HTTP / JSON| API

    API --> SERVICE

    SERVICE --> REG
    SERVICE --> POLICY
    SERVICE --> STD
    SERVICE --> EXEC

    EXEC -->|JSON stdin/stdout| AGENT
    SERVICE --> DB

    API --> DB
```

## 2.2 Architecture description

The architecture contains four main logical areas.

### Interaction layer

GitHub Copilot communicates with the MCP Gateway using MCP stdio transport.

The Demo CLI communicates directly with the Platform API using HTTP.

Neither client has direct access to the agent implementation.

### Protocol layer

The MCP Gateway exposes platform operations as MCP tools.

It translates MCP tool calls into HTTP requests.

The Gateway does not implement business logic, agent discovery, authorization or execution.

### Platform layer

The Platform API exposes HTTP endpoints and coordinates the existing platform service.

It is responsible for:

- Request validation.
- HTTP response formatting.
- Error-to-HTTP-status mapping.
- Delegation to the platform service.

The existing service remains responsible for registry resolution, policy validation, standards loading, agent execution and audit persistence.

### Agent and persistence layer

The Code Review Agent remains an independent Python process.

It receives JSON through stdin and returns JSON through stdout.

SQLite remains the persistence mechanism for execution records.

## 2.3 Architectural boundaries

| Component | Responsibility | Must not own |
|---|---|---|
| Developer / Copilot | Request platform operations | Platform business logic |
| MCP Gateway | MCP protocol and HTTP client | Agent execution or authorization decisions |
| Platform API | HTTP endpoints and request validation | MCP protocol implementation |
| Platform Service | Coordinate platform operations | HTTP or MCP protocol details |
| Agent Registry | Describe available agents | Agent execution |
| Execution Policy | Validate demo identity and permissions | Real enterprise identity |
| Standards Resolver | Load enterprise standards | Agent implementation |
| Agent Execution | Start and monitor subprocess | Registry ownership |
| Code Review Agent | Analyze supplied source code | Platform API or persistence |
| SQLite | Persist execution records | Business orchestration |

## 2.4 Critical architectural rule

The communication path must be:

**GitHub Copilot → MCP Gateway → Platform API → Platform Service → Agent**

The following direct dependencies are prohibited:

- MCP Gateway → Code Review Agent.
- MCP Gateway → Platform Service.
- MCP Gateway → Agent Registry.
- MCP Gateway → SQLite.
- Code Review Agent → Platform API.

The MCP Gateway must communicate with the platform exclusively through its HTTP interface.

---

# 3. Architecture principles

## 3.1 API as the central platform entry point

The Platform API is the central interface for clients.

The API must expose platform capabilities independently of the client protocol.

MCP is one client integration. The CLI is another.

Future clients, including the React Portal and external integrations, should be able to use the same API.

## 3.2 Protocol separation

MCP is a protocol adapter.

FastAPI is the HTTP interface.

Neither protocol adapter should own the platform's business rules.

## 3.3 Preserve existing business behavior

This increment is primarily an architectural separation.

It must not change:

- Agent identifiers.
- Agent registry format.
- Standards configuration format.
- Authorization behavior.
- Agent input/output contract.
- Execution result structure.
- SQLite storage behavior.
- CLI behavior.

Any required contract change must be explicitly documented and tested.

## 3.4 Explicit request validation

The Platform API must validate incoming requests using Pydantic.

Invalid requests must be rejected before calling the platform service.

Unknown request fields should be rejected rather than silently accepted.

## 3.5 Centralized error translation

The Platform API must translate known service exceptions into appropriate HTTP responses.

The MCP Gateway must translate HTTP failures and connectivity failures into meaningful MCP tool errors.

Internal stack traces and sensitive implementation details must not be returned to clients.

## 3.6 Local synchronous execution

The execution model remains synchronous.

The HTTP request waits for the agent subprocess to finish.

The API returns the final execution result.

Asynchronous execution and HTTP 202 responses are not part of this increment.

## 3.7 Explicit limitations

This increment does not introduce production-grade authentication, authorization, isolation or observability.

The existing demo identity and permission checks remain demonstration-level controls.

---

# 4. Repository structure

## 4.1 Target repository structure

The existing baseline structure is preserved.

```text
agent-platform/
│
├── apps/
│   ├── platform-api/
│   │   ├── agents.json
│   │   ├── api.py
│   │   └── service.py
│   │
│   └── mcp-gateway/
│       └── mcp_server.py
│
├── agents/
│   └── code-review/
│       ├── agent.yaml
│       └── review.py
│
├── config/
│   └── standards/
│       └── enterprise/
│           └── rules.yaml
│
├── samples/
│   ├── sample_bad.py
│   └── sample_fixed.py
│
├── tests/
│   ├── test_demo.py
│   └── test_api.py
│
├── .vscode/
│   └── mcp.json
│
├── demo_cli.py
├── pyproject.toml
├── uv.lock
├── README.md
├── .gitignore
└── docs/
    └── increments/
        ├── 01-baseline.md
        └── 02-platform-api.md
```

The exact existing files must be preserved unless a change is required by this specification.

## 4.2 File responsibilities

| File | Responsibility |
|---|---|
| `apps/platform-api/api.py` | Defines the FastAPI application and HTTP endpoints |
| `apps/platform-api/service.py` | Implements existing platform business logic |
| `apps/platform-api/agents.json` | Defines registered agents |
| `apps/mcp-gateway/mcp_server.py` | Exposes MCP tools and communicates with FastAPI |
| `tests/test_demo.py` | Preserves existing service unit tests |
| `tests/test_api.py` | Validates Platform API behavior |
| `.vscode/mcp.json` | Configures the local MCP Gateway |
| `demo_cli.py` | Exercises the Platform API |
| `pyproject.toml` | Declares Python dependencies |
| `uv.lock` | Locks dependency versions |
| `README.md` | Documents installation and execution |
| `docs/increments/02-platform-api.md` | Documents this increment |

No unnecessary architectural restructuring is required.

---

# 5. Platform API specifications

## 5.1 FastAPI application

**Component:** Platform API

**Implementation:** `apps/platform-api/api.py`

The application must:

- Create the FastAPI instance.
- Define the application title and version.
- Expose health information.
- Expose agent discovery.
- Expose execution creation.
- Expose execution retrieval.
- Delegate business operations to the existing service module.

The API must not contain agent implementation logic.

## 5.2 FR-01 — Health endpoint

**Endpoint:** `GET /health`

**Description:** Verify that the Platform API is responding.

Successful response:

```json
{
  "status": "ok"
}
```

Expected HTTP status: `200 OK`.

This endpoint is a basic application availability check. It does not guarantee that every downstream dependency is operational.

## 5.3 FR-02 — Agent discovery

**Endpoint:** `GET /agents`

**Description:** Retrieve the enabled agents from the existing registry.

**Implementation:**

1. Receive the HTTP request.
2. Call the existing platform service.
3. Resolve the agent registry.
4. Exclude disabled agents.
5. Return the agent metadata.

The registry remains `apps/platform-api/agents.json`.

The registry format must not change in this increment.

Expected HTTP status: `200 OK`.

## 5.4 FR-03 — Agent invocation

**Endpoint:** `POST /executions`

**Description:** Request synchronous execution of a registered agent.

### Request model

The request must use a Pydantic model.

| Field | Type | Required | Default | Validation |
|---|---|---|---|---|
| `agent` | String | No | `code-review-agent` | 1–128 characters |
| `code` | String | Yes | — | 1–100,000 characters |
| `user` | String | No | `demo-developer` | 1–128 characters |

Unknown fields must be rejected.

Example request:

```json
{
  "agent": "code-review-agent",
  "code": "API_KEY = 'example-secret'",
  "user": "demo-developer"
}
```

### Execution flow

1. Receive the HTTP request.
2. Validate the request with Pydantic.
3. Call the existing platform service.
4. Resolve the agent from the registry.
5. Validate the demo identity and permission.
6. Load enterprise standards.
7. Execute the independent Python subprocess.
8. Persist the execution result.
9. Return the structured result.

### Response

The API must preserve the execution response contract established by the baseline.

Example structure:

```json
{
  "executionId": "generated-uuid",
  "agent": "code-review-agent",
  "standardsVersion": "1.0.0",
  "status": "succeeded",
  "findings": []
}
```

The actual findings depend on the source code.

Expected HTTP status: `200 OK`.

The operation is synchronous; it must not return `202 Accepted` in this increment.

## 5.5 FR-04 — Execution retrieval

**Endpoint:** `GET /executions/{execution_id}`

**Description:** Retrieve an execution previously persisted in SQLite.

The API must:

1. Receive the execution identifier.
2. Call the existing service.
3. Retrieve the stored execution.
4. Return the execution details.
5. Return HTTP 404 if the execution does not exist.

The response must preserve the baseline execution structure.

## 5.6 FR-05 — Request validation

The Platform API must validate requests before calling the platform service.

Validation requirements:

- Source code cannot be empty.
- Source code cannot exceed 100,000 characters.
- Agent identifier cannot be empty.
- User identifier cannot be empty.
- Unknown JSON fields are rejected.
- Invalid requests return HTTP 422 through FastAPI's validation mechanism.

The service must retain its own business validation. API validation does not replace business validation.

## 5.7 FR-06 — HTTP error handling

The API must map known service exceptions to HTTP responses.

| HTTP status | Condition |
|---|---|
| 400 | Unknown or disabled agent, invalid standards configuration or other known business validation error |
| 403 | Demo authorization rejected |
| 404 | Execution identifier not found |
| 422 | Invalid HTTP request |
| 500 | Unexpected internal application failure |

Error responses must not expose internal stack traces.

The exact behavior for an unknown execution identifier must be consistent: the service may return `None` or raise a documented `ValueError`, and the API must map that behavior to HTTP 404.

---

# 6. MCP Gateway specifications

## 6.1 Component objective

The MCP Gateway exposes the platform operations to GitHub Copilot.

It communicates with the Platform API using HTTP/JSON.

It must not import the platform service or agent implementation.

## 6.2 Configuration

The Platform API URL is configurable using:

`PLATFORM_API`

Default:

`http://127.0.0.1:8000`

HTTP timeout is configurable using:

`PLATFORM_API_TIMEOUT`

Default:

`30` seconds.

## 6.3 FR-07 — MCP agent discovery

**Tool:** `list_agents`

**Description:** Return the enabled agents available on the platform.

**Implementation:**

1. Receive the MCP tool invocation.
2. Send `GET /agents` to the Platform API.
3. Validate that the response is a list.
4. Return the agent metadata.

The MCP Gateway must not read `agents.json` directly.

## 6.4 FR-08 — MCP agent invocation

**Tool:** `invoke_agent`

**Arguments:**

| Field | Type | Required | Default |
|---|---|---|---|
| `code` | String | Yes | — |
| `agent` | String | No | `code-review-agent` |
| `user` | String | No | `demo-developer` |

**Implementation:**

1. Receive the MCP invocation.
2. Build the HTTP request body.
3. Send `POST /executions`.
4. Check the HTTP response.
5. Return the structured execution result.

The Gateway must not execute the agent itself.

## 6.5 FR-09 — MCP execution retrieval

**Tool:** `get_execution`

**Argument:**

| Field | Type | Required |
|---|---|---|
| `execution_id` | String | Yes |

**Implementation:**

1. Receive the MCP invocation.
2. Send `GET /executions/{execution_id}`.
3. Check the HTTP response.
4. Return the execution record.

## 6.6 FR-10 — MCP HTTP error handling

The Gateway must handle:

- HTTP error responses.
- Platform API connection failures.
- Connection timeouts.
- Invalid JSON responses.
- Unexpected response structures.

Error messages must be meaningful to the MCP client.

The Gateway must not expose internal Python stack traces or sensitive implementation details.

## 6.7 FR-11 — MCP stdout protection

The MCP Gateway uses stdio for protocol communication.

Therefore:

- Standard output must be reserved for MCP protocol messages.
- Ordinary diagnostic output must not be written to stdout.
- Use stderr for diagnostic logging.
- Do not use `print()` for debugging in the MCP server.

---

# 7. Platform communication contracts

## 7.1 MCP Gateway to Platform API

The communication protocol is HTTP/JSON.

| MCP tool | HTTP method | Endpoint |
|---|---|---|
| `list_agents` | GET | `/agents` |
| `invoke_agent` | POST | `/executions` |
| `get_execution` | GET | `/executions/{execution_id}` |

The API URL is provided by `PLATFORM_API`.

## 7.2 Platform API to Platform Service

The API delegates to the existing service operations.

| Service operation | Responsibility |
|---|---|
| `agents()` | Return enabled agents |
| `invoke(agent, code, user)` | Validate and execute an agent |
| `execution(execution_id)` | Retrieve an execution record |

The service remains the owner of platform business logic.

## 7.3 Platform Service to Agent

The existing subprocess contract is preserved.

Input:

```json
{
  "code": "source code",
  "rules": []
}
```

Output:

```json
{
  "status": "succeeded",
  "findings": []
}
```

The agent remains independent of the Platform API.

## 7.4 Platform Service to SQLite

The existing SQLite persistence contract is preserved.

Each execution must retain:

- Execution identifier.
- Creation timestamp.
- Agent name.
- Status.
- Standards version.
- JSON result.

---

# 8. Sequence diagrams

## 8.1 Agent discovery through MCP

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API
    participant Service as Platform Service
    participant Registry as Agent Registry

    Developer->>Copilot: Request available agents
    Copilot->>MCP: list_agents()
    MCP->>API: GET /agents
    API->>Service: agents()
    Service->>Registry: Read agents.json
    Registry-->>Service: Enabled agents
    Service-->>API: Agent list
    API-->>MCP: HTTP 200 + JSON
    MCP-->>Copilot: Agent list
    Copilot-->>Developer: Display available agents
```

## 8.2 Agent execution through MCP

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API
    participant Service as Platform Service
    participant Policy as Execution Policy
    participant Standards as Standards YAML
    participant Agent as Code Review Agent
    participant DB as SQLite

    Developer->>Copilot: Request code review
    Copilot->>MCP: invoke_agent(code, agent)
    MCP->>API: POST /executions
    API->>API: Validate request
    API->>Service: invoke(agent, code, user)
    Service->>Policy: Validate identity and permission
    Policy-->>Service: Authorization result
    Service->>Standards: Load enterprise rules
    Standards-->>Service: Enabled rules and version
    Service->>Agent: JSON over stdin
    Agent-->>Service: JSON over stdout
    Service->>DB: Persist execution
    Service-->>API: Execution result
    API-->>MCP: HTTP 200 + JSON
    MCP-->>Copilot: Structured result
    Copilot-->>Developer: Display findings
```

## 8.3 Execution retrieval

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API
    participant Service as Platform Service
    participant DB as SQLite

    Developer->>Copilot: Request execution details
    Copilot->>MCP: get_execution(execution_id)
    MCP->>API: GET /executions/{id}
    API->>Service: execution(execution_id)
    Service->>DB: Query execution
    DB-->>Service: Stored execution
    Service-->>API: Execution details
    API-->>MCP: HTTP 200 + JSON
    MCP-->>Copilot: Execution details
    Copilot-->>Developer: Display audit information
```

## 8.4 API unavailable

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API

    Developer->>Copilot: Request agent list
    Copilot->>MCP: list_agents()
    MCP->>API: GET /agents
    API--xMCP: Connection refused or timeout
    MCP-->>Copilot: Platform API unavailable
    Copilot-->>Developer: Display meaningful error
```

---

# 9. Installation and execution

## 9.1 Prerequisites

- Python 3.12 or 3.13.
- uv installed.
- Git.
- Internet connectivity for dependency installation.
- Optional: VS Code and GitHub Copilot Chat with MCP support.

## 9.2 Create the working branch

From the repository root:

```bash
git switch 01-baseline
git status
git switch -c 02-platform-api
```

The working branch is:

`02-platform-api`

Do not discard uncommitted baseline changes when switching branches.

## 9.3 Install dependencies

From the repository root:

```bash
uv sync
```

Required runtime dependencies include:

- FastAPI.
- Uvicorn.
- Pydantic.
- HTTPX.
- FastMCP.
- PyYAML.

If a dependency is missing:

```bash
uv add fastapi uvicorn pydantic httpx fastmcp pyyaml
```

Then:

```bash
uv sync
```

The project must use `pyproject.toml` and `uv.lock`.

## 9.4 Start the Platform API

From the repository root:

```bash
uv run uvicorn api:app \
  --app-dir apps/platform-api \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

Expected local URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

## 9.5 Test the health endpoint

```bash
curl -i http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

Expected status: `200 OK`.

## 9.6 Test agent discovery

```bash
curl -i http://127.0.0.1:8000/agents
```

Expected behavior:

- The request succeeds.
- The enabled Code Review Agent is returned.
- Disabled agents are excluded.

## 9.7 Test agent execution

```bash
curl -i -X POST http://127.0.0.1:8000/executions \
  -H "Content-Type: application/json" \
  -d '{
    "agent": "code-review-agent",
    "code": "API_KEY = '\''example-secret'\''\n# TODO: fix this",
    "user": "demo-developer"
  }'
```

Expected behavior:

- The request is validated.
- The agent is resolved.
- The demo authorization policy is applied.
- Enterprise standards are loaded.
- The independent subprocess is executed.
- The result is persisted in SQLite.
- A structured response is returned.

## 9.8 Test execution retrieval

Replace `EXECUTION_ID` with the actual identifier returned by the previous request.

```bash
curl -i \
  http://127.0.0.1:8000/executions/EXECUTION_ID
```

Expected behavior:

- The stored execution is returned.
- An unknown identifier returns HTTP 404.

## 9.9 Start the MCP Gateway

Keep the Platform API running.

In a second terminal:

```bash
PLATFORM_API=http://127.0.0.1:8000 \
uv run python apps/mcp-gateway/mcp_server.py
```

The MCP Gateway must start using stdio.

It must not require direct access to the agent source code or platform service.

## 9.10 Configure GitHub Copilot MCP

Create or update `.vscode/mcp.json`.

```json
{
  "servers": {
    "enterprise-agents": {
      "type": "stdio",
      "command": "/ABSOLUTE/PATH/TO/agent-platform/.venv/bin/python",
      "args": [
        "/ABSOLUTE/PATH/TO/agent-platform/apps/mcp-gateway/mcp_server.py"
      ],
      "env": {
        "PLATFORM_API": "http://127.0.0.1:8000",
        "PLATFORM_API_TIMEOUT": "30"
      }
    }
  }
}
```

Replace the absolute paths with the actual repository paths.

The Platform API must be running before invoking the MCP tools.

Restart the MCP server in VS Code after changing its configuration.

## 9.11 Run the CLI demonstration

With the Platform API running:

```bash
uv run python demo_cli.py
```

Expected behavior:

- `sample_bad.py` produces `SEC-001` and `QUAL-001`.
- `sample_fixed.py` produces no findings.
- Both executions are persisted in SQLite.
- Execution identifiers are displayed.

The CLI must continue to communicate through HTTP.

It must not import the agent implementation directly.

---

# 10. Automated tests

## 10.1 Existing unit tests

The six baseline unit tests must continue to pass.

| ID | Test | Expected result |
|---|---|---|
| UT-01 | `test_catalog` | Registry returns the Code Review Agent |
| UT-02 | `test_findings_and_audit` | Findings are returned and persisted |
| UT-03 | `test_fixed` | Fixed source returns no findings |
| UT-04 | `test_policy` | Unauthorized user is rejected |
| UT-05 | `test_unknown_agent` | Unknown agent is rejected |
| UT-06 | `test_empty_code` | Empty source code is rejected |

## 10.2 New API tests

The following tests must be implemented as part of this increment.

| ID | Test | Expected result |
|---|---|---|
| API-01 | `test_health` | HTTP 200 and status `ok` |
| API-02 | `test_list_agents` | HTTP 200 and enabled agent returned |
| API-03 | `test_create_execution` | HTTP 200 and structured result |
| API-04 | `test_get_execution` | HTTP 200 and persisted execution |
| API-05 | `test_unknown_execution` | HTTP 404 |
| API-06 | `test_unknown_agent` | HTTP 400 |
| API-07 | `test_unauthorized_user` | HTTP 403 |
| API-08 | `test_empty_code` | HTTP 422 |
| API-09 | `test_code_too_large` | HTTP 422 |
| API-10 | `test_extra_request_field` | HTTP 422 |
| API-11 | `test_invalid_content_type_or_body` | Appropriate HTTP validation error |
| API-12 | `test_execution_persists_after_new_request` | Previously persisted record remains available |

API tests should use a temporary SQLite database and isolated test configuration.

Tests must not modify the developer's persistent database.

## 10.3 MCP validation

The MCP integration must be validated through an actual MCP client or MCP test client.

| ID | Test | Expected result |
|---|---|---|
| MCP-01 | `list_agents` | Agent list is returned through HTTP |
| MCP-02 | `invoke_agent` | Structured execution result is returned |
| MCP-03 | `get_execution` | Stored execution is returned |
| MCP-04 | Platform API unavailable | Meaningful connection error |
| MCP-05 | Platform API timeout | Meaningful timeout error |
| MCP-06 | Platform API returns HTTP error | Error is propagated to the MCP client |

These tests must validate the MCP-to-HTTP boundary rather than calling the service directly.

---

# 11. Acceptance criteria

The increment is accepted when the following conditions are satisfied.

## AC-01 — Git

- The working branch is `02-platform-api`.
- The baseline branch remains unchanged.
- All increment changes are committed.

## AC-02 — Platform API

- FastAPI starts successfully.
- `GET /health` returns HTTP 200.
- `GET /agents` returns enabled agents.
- `POST /executions` executes an agent.
- `GET /executions/{execution_id}` retrieves a persisted execution.

## AC-03 — Request validation

- Empty source code is rejected.
- Oversized source code is rejected.
- Unknown request fields are rejected.
- Invalid requests do not invoke the agent.

## AC-04 — MCP integration

- The MCP Gateway starts using stdio.
- All three MCP tools are available.
- The Gateway communicates with FastAPI using HTTP.
- The Gateway does not import platform business services.
- The Gateway does not execute agents directly.
- Standard output is not polluted by diagnostic messages.

## AC-05 — Existing behavior

- The existing agent registry works.
- The existing authorization policy works.
- Enterprise standards are still loaded.
- The Code Review Agent executes as a subprocess.
- SQLite persistence works.
- The existing CLI works.

## AC-06 — Error handling

- Unauthorized requests return HTTP 403.
- Unknown agents return HTTP 400.
- Unknown executions return HTTP 404.
- Invalid request bodies return HTTP 422.
- MCP connectivity failures are handled.
- Internal stack traces are not exposed.

## AC-07 — Tests

- All six existing unit tests pass.
- New API tests pass.
- MCP integration is validated.
- Tests use temporary databases where appropriate.

## AC-08 — Documentation

- Platform API endpoints are documented.
- MCP HTTP communication is documented.
- Installation instructions are updated.
- VS Code MCP configuration is documented.
- Known limitations are explicit.

---

# 12. Definition of Done

Increment 02 is complete when:

1. Branch `02-platform-api` exists.
2. FastAPI is implemented as the central platform entry point.
3. The health endpoint works.
4. Agent discovery works through HTTP.
5. Agent invocation works through HTTP.
6. Execution retrieval works through HTTP.
7. MCP Gateway communicates with FastAPI.
8. MCP Gateway does not directly access platform business logic.
9. MCP Gateway does not directly execute agents.
10. The Code Review Agent remains an independent subprocess.
11. SQLite execution persistence remains functional.
12. The existing CLI continues to work.
13. All existing unit tests pass.
14. New API tests pass.
15. MCP integration is validated.
16. Documentation reflects the actual implementation.
17. No functionality beyond the agreed scope is introduced.
18. Changes are committed with an appropriate Git commit message.

---

# 13. Security considerations and known limitations

This increment improves architectural separation but does not establish a production security boundary.

| Area | Current behavior | Limitation |
|---|---|---|
| API authentication | No authentication | Local demonstrator only |
| Authorization | Hardcoded demo identity | Not enterprise authorization |
| MCP transport | Local stdio | No remote MCP authentication |
| API transport | Local HTTP | No TLS configuration |
| Agent execution | Python subprocess | No strong isolation |
| Input validation | Pydantic request validation | Not comprehensive source-code inspection |
| Agent registry | JSON file | No persistent registry governance |
| Standards | YAML configuration | No approval or lifecycle management |
| Persistence | SQLite | No distributed database architecture |
| Audit | Execution records | No tamper-resistant audit |
| Secrets | No secret management | Demonstration use only |

**Important:** The MCP Gateway and Platform API must only be used with non-confidential demonstration code under this increment.

The `user` request field remains a demo identity. It must not be treated as proof of identity.

The Platform API must not be exposed publicly without appropriate authentication, authorization, network restrictions and transport security.

---

# 14. Operational considerations

## 14.1 Configuration

| Configuration | Location | Purpose |
|---|---|---|
| Agent registry | `apps/platform-api/agents.json` | Agent definitions |
| Agent manifest | `agents/code-review/agent.yaml` | Agent metadata |
| Enterprise standards | `config/standards/enterprise/rules.yaml` | Review rules |
| Platform API URL | `PLATFORM_API` | MCP Gateway API endpoint |
| HTTP timeout | `PLATFORM_API_TIMEOUT` | MCP-to-API timeout |
| SQLite database | `DEMO_DB` | Execution persistence |

## 14.2 Runtime processes

Two separate processes are required:

1. Platform API: FastAPI/Uvicorn.
2. MCP Gateway: FastMCP stdio server.

The MCP Gateway is started by VS Code when the configured MCP server is activated.

The Platform API must be available before MCP operations are requested.

## 14.3 Logging

The MCP Gateway must not write ordinary logs to stdout.

The Platform API should use stderr or an appropriate logging handler for diagnostics.

Centralized structured logging and correlation IDs are future capabilities.

## 14.4 Failure behavior

If the Platform API is unavailable:

- MCP tool invocations must fail with a meaningful error.
- The Gateway must not attempt direct agent execution.
- The Gateway must not silently bypass the Platform API.
- No execution should be reported as successful unless the API confirms it.

---

# 15. Risks and technical debt

| ID | Risk / technical debt | Future consideration |
|---|---|---|
| TD-01 | Hardcoded demo identity | Integrate authentication |
| TD-02 | Static authorization | Introduce Policy Engine |
| TD-03 | SQLite persistence | Introduce PostgreSQL |
| TD-04 | JSON registry | Introduce Dynamic Agent Registry |
| TD-05 | Synchronous execution | Introduce Execution Manager |
| TD-06 | Subprocess isolation is limited | Introduce dedicated Agent Executor |
| TD-07 | No API authentication | Integrate identity provider |
| TD-08 | No centralized logging | Introduce structured observability |
| TD-09 | No API versioning | Establish versioned API contracts |
| TD-10 | No remote MCP transport | Consider Streamable HTTP |
| TD-11 | No rate limiting | Introduce API protection |
| TD-12 | No correlation ID | Introduce request and execution correlation |
| TD-13 | No centralized API dependency container | Introduce explicit application bootstrap |
| TD-14 | No dedicated API schema package | Introduce shared platform contracts when justified |

---

# 16. Architecture decision records

The following decisions are established for Increment 02.

| ADR | Decision | Rationale |
|---|---|---|
| ADR-009 | Introduce FastAPI as the central Platform API | Establish a stable HTTP interface |
| ADR-010 | MCP Gateway communicates through HTTP | Separate MCP protocol from platform business logic |
| ADR-011 | Preserve synchronous execution | Avoid introducing unnecessary orchestration complexity |
| ADR-012 | Preserve existing service implementation | Minimize functional changes during architectural refactoring |
| ADR-013 | Use Pydantic for HTTP request validation | Provide explicit and consistent input validation |
| ADR-014 | Preserve existing REST endpoints | Maintain compatibility with the baseline |
| ADR-015 | Keep MCP stdio transport | Preserve local GitHub Copilot integration |

---

# 17. Future evolution

The following roadmap extends the Platform API foundation.

| Increment | Target capability |
|---|---|
| 01 | Baseline demonstrator |
| 02 | Platform API foundation and MCP-to-HTTP separation |
| 03 | Dynamic Agent Registry |
| 04 | PostgreSQL persistence |
| 05 | Agent SDK |
| 06 | Dedicated Agent Executor |
| 07 | Standards Resolver |
| 08 | Team Registry |
| 09 | Authentication |
| 10 | Policy Engine and authorization |
| 11 | Execution Manager |
| 12 | Audit Service |
| 13 | Guardrails |
| 14 | PII Protection |
| 15 | Agent SDK lifecycle hooks |
| 16 | Operational Security Agent |
| 17 | Operational Python API Agent |
| 18 | Agent evaluations |
| 19 | Quality gates |
| 20 | React Portal |
| 21 | Git repository integration |
| 22 | Docker Compose deployment and end-to-end validation |

This roadmap describes planned capabilities. It does not imply that they are implemented.

---

# 18. Final increment statement

Increment 02 establishes FastAPI as the central entry point of the Enterprise Agent Platform.

The MCP Gateway becomes a protocol adapter that communicates with the Platform API over HTTP.

The Platform API delegates business operations to the existing platform service, which remains responsible for registry resolution, authorization, standards loading, subprocess execution and SQLite persistence.

The complete execution path becomes:

**Developer → GitHub Copilot → MCP Gateway → Platform API → Platform Service → Registry and Policy Validation → Enterprise Standards → Independent Agent → SQLite Audit → Execution Result.**

This increment preserves the local synchronous execution model and all baseline business behavior.

It establishes the architectural separation required for subsequent increments, particularly the Dynamic Agent Registry, PostgreSQL persistence, Agent SDK and dedicated Agent Executor.

Increment 02 is an architectural foundation, not a production security or scalability milestone.
