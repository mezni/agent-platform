# Enterprise Agent Platform
## Baseline — Architecture and Technical Specification

| Field | Value |
|---|---|
| Project | Enterprise Agent Platform |
| Version | 0.1.0 |
| Baseline branch | `01-baseline` |
| Status | Initial demonstrator |
| Architecture style | Local, synchronous, service-oriented prototype |
| Backend | Python, FastAPI |
| Agent communication | JSON over stdin/stdout |
| Agent discovery and invocation | MCP over stdio |
| Persistence | SQLite |
| Configuration | JSON and YAML |
| Runtime | Local Python subprocess |

---

# 1. Objective

## 1.1 Business objective

Establish the first working version of an Enterprise Agent Platform capable of demonstrating how an organization can expose and govern specialized agents through a centralized platform.

The baseline demonstrates the fundamental interaction between:

- A developer using GitHub Copilot in VS Code.
- An MCP Gateway exposing platform capabilities.
- A Platform API managing agent discovery and execution.
- A centralized agent registry.
- Enterprise standards and execution policies.
- An independent Python agent.
- An audit store recording completed executions.

The baseline is a technical demonstrator. It establishes the initial architecture and provides a foundation for subsequent increments.

## 1.2 Technical objective

Demonstrate the following capabilities:

1. Discover an available enterprise agent.
2. Invoke an agent through an HTTP API.
3. Invoke the same agent through MCP tools.
4. Validate the requested agent against the registry.
5. Apply a basic execution authorization policy.
6. Load enterprise standards from YAML configuration.
7. Execute the agent as an independent Python subprocess.
8. Return structured findings.
9. Persist execution results in SQLite.
10. Retrieve a previously completed execution.

## 1.3 Scope

### In scope

- One Platform API.
- One MCP Gateway.
- One independent Code Review Agent.
- One enterprise standards configuration.
- One local SQLite audit database.
- A basic JSON agent registry.
- A local command-line demonstration.
- Automated unit tests.

### Out of scope

The following capabilities are not part of this baseline:

- Real user authentication or OAuth/OIDC.
- Multi-team identity and ownership management.
- Production-grade authorization.
- PostgreSQL.
- Azure deployment.
- Docker-based deployment.
- Agent execution queues or asynchronous orchestration.
- Strong runtime isolation or sandboxing.
- GitHub repository integration.
- Secret management.
- PII detection and masking.
- React administration portal.
- Agent version lifecycle management.
- Automated agent quality evaluations.
- Production security scanning.

---

# 2. Architecture overview

## 2.1 Architecture diagram

The following diagram represents the implemented baseline architecture.

```mermaid
flowchart TD
    DEV["Developer"]
    COPILOT["GitHub Copilot<br/>VS Code"]
    MCP["MCP Gateway<br/>stdio"]
    API["Platform API<br/>FastAPI"]
    REG["Agent Registry<br/>agents.json"]
    POLICY["Execution Policy<br/>Demo identity + permission"]
    STD["Standards Resolver<br/>rules.yaml"]
    EXEC["Agent Execution<br/>Python subprocess"]
    AGENT["Code Review Agent<br/>review.py"]
    DB[("SQLite<br/>Execution Audit")]
    CLI["Demo CLI"]
    SAMPLES["Sample Python Files"]

    DEV --> COPILOT
    COPILOT <-->|MCP tools| MCP
    MCP -->|HTTP| API
    CLI -->|HTTP| API

    API --> REG
    API --> POLICY
    API --> STD
    API --> EXEC

    EXEC -->|JSON stdin/stdout| AGENT
    EXEC --> DB
    API --> DB

    SAMPLES --> CLI
```

## 2.2 Architecture description

The architecture is composed of four main logical areas.

**Interaction layer**

GitHub Copilot communicates with the MCP Gateway using the MCP stdio transport. A separate Demo CLI provides a way to demonstrate the API without Copilot.

**Platform layer**

The Platform API exposes HTTP endpoints and coordinates agent discovery, policy validation, standards loading, execution and audit persistence.

**Agent layer**

The Code Review Agent is an independent Python process. It receives JSON input and returns JSON output. It does not import the Platform API.

**Persistence and configuration layer**

The agent registry and enterprise standards are stored in JSON and YAML files. Execution history is stored in SQLite.

## 2.3 Architectural boundaries

| Component | Responsibility | Must not own |
|---|---|---|
| MCP Gateway | Expose platform operations through MCP | Business authorization decisions |
| Platform API | Coordinate platform operations | MCP protocol implementation |
| Agent Registry | Describe available agents | Agent execution |
| Policy validation | Validate demo identity and permission | Real enterprise identity |
| Standards configuration | Define review rules | Agent implementation |
| Code Review Agent | Analyze supplied source code | Platform registry or audit persistence |
| SQLite | Persist execution records | Business orchestration |

---

# 3. Architecture principles

The following principles describe the baseline design and the architectural direction to preserve in future increments.

## 3.1 Separation of responsibilities

The MCP Gateway is a protocol adapter. The Platform API owns the platform workflow.

The agent performs its own specialized task and does not depend on internal Platform API modules.

## 3.2 Independent agents

Agents communicate through a defined JSON input/output boundary.

The current contract is:

- Input: JSON received through standard input.
- Output: JSON written to standard output.
- Failure: JSON error response and non-zero process exit code.

This allows the platform to execute an agent without importing its Python implementation.

## 3.3 Centralized governance

The platform owns the registry, execution permission check and enterprise standards configuration.

Agents receive the rules they need for execution rather than independently managing enterprise configuration.

## 3.4 Configuration over implementation

Enterprise rules are defined in YAML.

The baseline demonstrates that a non-mandatory rule can be disabled without changing the agent implementation.

Mandatory rules cannot be disabled through the current standards validation.

## 3.5 Traceability

Each execution receives a unique execution identifier.

The platform stores:

- Execution ID.
- Creation timestamp.
- Agent name.
- Execution status.
- Standards version.
- Execution result.

## 3.6 Local-first execution

The baseline runs locally using Python processes and SQLite.

It does not require Azure services, PostgreSQL or container infrastructure.

## 3.7 Explicit limitations

The baseline is a demonstrator, not a production security boundary.

The subprocess model does not provide strong isolation. The demo identity is hardcoded. The source analysis is intentionally simple.

These limitations must remain visible in the documentation and must not be interpreted as implemented enterprise controls.

---

# 4. Repository structure

## 4.1 Baseline repository structure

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
│   └── test_demo.py
│
├── demo_cli.py
├── pyproject.toml
├── uv.lock
├── README.md
└── .gitignore
```

The `pyproject.toml` and `uv.lock` are the dependency-management files for the repository, using `uv`. The legacy `requirements.txt` is not part of the intended repository structure.

Generated files such as `demo.db`, `__pycache__` and `.pyc` files are runtime artifacts and should not be committed.

## 4.2 File responsibilities

| File | Responsibility |
|---|---|
| `apps/platform-api/api.py` | Defines the FastAPI application and HTTP endpoints |
| `apps/platform-api/service.py` | Implements registry lookup, standards validation, policy checks, subprocess execution and audit persistence |
| `apps/platform-api/agents.json` | Defines registered agents, entrypoints, capabilities and permissions |
| `apps/mcp-gateway/mcp_server.py` | Exposes platform operations as MCP tools |
| `agents/code-review/agent.yaml` | Declares agent metadata, runtime, capabilities and requested permissions |
| `agents/code-review/review.py` | Implements source-code review rules |
| `config/standards/enterprise/rules.yaml` | Defines enterprise standards and mandatory rules |
| `samples/sample_bad.py` | Demonstrates code containing review findings |
| `samples/sample_fixed.py` | Demonstrates code without expected findings |
| `demo_cli.py` | Exercises the Platform API without Copilot |
| `tests/test_demo.py` | Contains the six existing automated tests |
| `pyproject.toml` | Declares project metadata and Python dependencies |
| `uv.lock` | Locks dependency versions |
| `README.md` | Documents setup and demonstration instructions |
| `.gitignore` | Excludes local and generated files |

---

# 5. Functional specifications

## FR-01 — Agent discovery

**Description:** The platform must expose the list of enabled agents.

**Implementation:**
- The registry is stored in `apps/platform-api/agents.json`.
- The service reads the registry.
- Disabled agents are excluded from the returned list.

**Endpoint:** `GET /agents`

**Expected result:** A JSON list containing the enabled agents and their metadata.

## FR-02 — Agent metadata

**Description:** Each agent must have a declaration describing its identity and execution requirements.

**Implementation:**

The Code Review Agent manifest declares:

- API version.
- Agent kind.
- Name.
- Version.
- Owner.
- Runtime type.
- Capabilities.
- Applicable standards.
- Requested permissions.
- Execution timeout.

**Manifest:** `agents/code-review/agent.yaml`

The baseline stores the executable registry separately in `agents.json`. The manifest is descriptive; the current execution service uses the JSON registry to resolve the entrypoint.

## FR-03 — Execution request

**Description:** A client must be able to request execution of a registered agent.

**Endpoint:** `POST /executions`

**Request fields:**

| Field | Type | Description |
|---|---|---|
| `agent` | String | Agent name; defaults to `code-review-agent` |
| `code` | String | Source code to analyze |
| `user` | String | Demo user; defaults to `demo-developer` |

**Validation:**
- Code must be a non-empty string.
- Code must not exceed 100,000 characters.
- Agent must exist and be enabled.
- User must match the demo identity.
- Agent must have the `source.read` permission.

## FR-04 — Execution authorization

**Description:** The platform must reject unauthorized execution requests.

**Current implementation:**

- Accepted demo identity: `demo-developer`.
- Required permission: `source.read`.
- Unauthorized requests return HTTP 403.

**Limitation:** This is a hardcoded demonstration policy, not enterprise authentication or authorization.

## FR-05 — Enterprise standards

**Description:** The platform must load enterprise review rules from centralized configuration.

**Configuration:** `config/standards/enterprise/rules.yaml`

Current rules:

| Rule | Description | Severity | Mandatory |
|---|---|---|---|
| SEC-001 | Demonstrative hardcoded API key detection | High | Yes |
| QUAL-001 | TODO marker detection | Low | No |

The standards version is `1.0.0`.

Mandatory rules cannot be disabled. Non-mandatory rules can be disabled through configuration.

## FR-06 — Agent execution

**Description:** The platform must execute the selected agent independently.

**Implementation:**
1. Resolve the registered agent entrypoint.
2. Validate that the entrypoint is within the approved Code Review Agent directory.
3. Build a JSON payload containing source code and enabled rules.
4. Start a Python subprocess.
5. Send the payload through standard input.
6. Capture standard output and standard error.
7. Parse the returned JSON.
8. Handle execution errors and timeout.

The current subprocess timeout is 15 seconds.

## FR-07 — Review findings

**Description:** The Code Review Agent must return structured findings.

**Current detection rules:**

- `SEC-001`: Detects demonstrative hardcoded `API_KEY` or `SECRET_KEY` assignments.
- `QUAL-001`: Detects lines containing `TODO`.

Each finding contains:

| Field | Description |
|---|---|
| `rule` | Rule identifier |
| `severity` | Finding severity |
| `line` | Source line number |
| `message` | Finding description |

The agent returns a status and a findings list.

**Important limitation:** These are demonstration checks based on line-level matching and regular expressions. They are not a comprehensive security analyzer.

## FR-08 — Execution persistence

**Description:** The platform must retain completed execution records.

**Technology:** SQLite.

**Database:** `demo.db` by default. The path can be overridden using the `DEMO_DB` environment variable.

**Current table:** `executions`

| Column | Description |
|---|---|
| `id` | Execution identifier |
| `created_at` | UTC creation timestamp |
| `agent` | Executed agent |
| `status` | Execution status |
| `rules_version` | Standards version |
| `result` | JSON execution result |

## FR-09 — Execution retrieval

**Description:** A client must be able to retrieve a previously recorded execution.

**Endpoint:** `GET /executions/{execution_id}`

The response includes the execution identifier, timestamp, agent, status, standards version and stored result.

An unknown execution returns HTTP 404.

## FR-10 — MCP integration

**Description:** The platform must expose its principal operations through MCP.

**Transport:** stdio.

**MCP tools:**

| Tool | Function |
|---|---|
| `list_agents` | Lists available agents |
| `invoke_agent` | Invokes an agent with supplied source code |
| `get_execution` | Retrieves an execution by identifier |

The MCP Gateway calls the Platform API over HTTP.

The Gateway does not independently implement the registry or authorization policy.

## FR-11 — CLI demonstration

**Description:** The baseline must be demonstrable without GitHub Copilot.

The CLI:
1. Reads `sample_bad.py`.
2. Sends the source to the Platform API.
3. Reads `sample_fixed.py`.
4. Sends the second source to the Platform API.
5. Displays execution status, findings and execution identifiers.

---

# 6. Component inventory

| Component | Type | Status | Technology |
|---|---|---|---|
| Platform API | Backend application | Implemented | FastAPI |
| Platform service | Application/service logic | Implemented | Python |
| Agent registry | Configuration | Implemented | JSON |
| MCP Gateway | Protocol adapter | Implemented | FastMCP |
| Code Review Agent | Independent agent | Implemented | Python subprocess |
| Agent manifest | Agent metadata | Implemented | YAML |
| Enterprise standards | Governance configuration | Implemented | YAML |
| Execution audit | Persistence | Implemented | SQLite |
| Demo CLI | Demonstration client | Implemented | Python, HTTPX |
| Unit test suite | Automated tests | Implemented | unittest |
| GitHub Copilot integration | MCP client | Demonstration configuration documented | VS Code |
| PostgreSQL | Database | Not implemented | — |
| Authentication service | Identity | Not implemented | — |
| Policy engine | Enterprise authorization | Not implemented | — |
| Agent Executor service | Dedicated execution plane | Not implemented | — |
| React Portal | User interface | Not implemented | — |
| Azure infrastructure | Cloud deployment | Not implemented | — |

---

# 7. API specification

## 7.1 Health endpoint

`GET /health`

Purpose: Verify that the Platform API is responding.

Successful response:

```json
{
  "status": "ok"
}
```

## 7.2 Agent listing

`GET /agents`

Purpose: Retrieve enabled agents.

## 7.3 Agent invocation

`POST /executions`

Example request:

```json
{
  "agent": "code-review-agent",
  "code": "API_KEY = 'example-secret'",
  "user": "demo-developer"
}
```

The `user` field defaults to `demo-developer` when omitted.

Example response structure:

```json
{
  "executionId": "generated-uuid",
  "agent": "code-review-agent",
  "standardsVersion": "1.0.0",
  "status": "succeeded",
  "findings": []
}
```

The actual findings depend on the supplied source code.

## 7.4 Execution retrieval

`GET /executions/{execution_id}`

Purpose: Retrieve an execution already persisted in SQLite.

## 7.5 HTTP error behavior

| HTTP status | Condition |
|---|---|
| 400 | Invalid input, unknown/disabled agent or invalid standards configuration |
| 403 | Execution authorization rejected |
| 404 | Execution identifier not found |
| 500 | Unexpected application error |

---

# 8. Sequence diagrams

## 8.1 Agent discovery through Copilot

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API
    participant Registry as Agent Registry

    Developer->>Copilot: Request available agents
    Copilot->>MCP: list_agents()
    MCP->>API: GET /agents
    API->>Registry: Read agents.json
    Registry-->>API: Enabled agents
    API-->>MCP: Agent list
    MCP-->>Copilot: Agent list
    Copilot-->>Developer: Display available agents
```

## 8.2 Agent execution

```mermaid
sequenceDiagram
    actor Developer
    participant Copilot as GitHub Copilot
    participant MCP as MCP Gateway
    participant API as Platform API
    participant Service as Platform Service
    participant Registry as Agent Registry
    participant Policy as Policy Validation
    participant Standards as Standards YAML
    participant Agent as Code Review Agent
    participant DB as SQLite

    Developer->>Copilot: Request code review
    Copilot->>MCP: invoke_agent(code, agent)
    MCP->>API: POST /executions
    API->>Service: invoke(agent, code, user)
    Service->>Service: Validate code
    Service->>Registry: Resolve agent
    Registry-->>Service: Agent metadata
    Service->>Policy: Validate identity and permission
    Policy-->>Service: Authorization result
    Service->>Standards: Load enterprise rules
    Standards-->>Service: Enabled rules and version
    Service->>Agent: Start subprocess with JSON stdin
    Agent-->>Service: JSON findings on stdout
    Service->>DB: Persist execution
    Service-->>API: Execution result and ID
    API-->>MCP: HTTP response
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
    participant DB as SQLite

    Developer->>Copilot: Request execution details
    Copilot->>MCP: get_execution(execution_id)
    MCP->>API: GET /executions/{id}
    API->>DB: Query execution record
    DB-->>API: Stored execution
    API-->>MCP: Execution details
    MCP-->>Copilot: Execution details
    Copilot-->>Developer: Display audit information
```

---

# 9. Installation and execution

## 9.1 Prerequisites

- Python 3.12 or 3.13.
- `uv` installed.
- Git.
- Internet connectivity for dependency installation.
- Optional: VS Code and GitHub Copilot Chat with MCP support.

## 9.2 Install dependencies

From the repository root:

```bash
uv sync
```

This uses `pyproject.toml` and `uv.lock`.

## 9.3 Run automated tests

```bash
uv run python -m unittest discover -s tests -v
```

Expected result: six tests pass.

## 9.4 Start the Platform API

```bash
uv run uvicorn api:app --app-dir apps/platform-api --host 127.0.0.1 --port 8000
```

API documentation:

`http://127.0.0.1:8000/docs`

Health check:

`http://127.0.0.1:8000/health`

Agent listing:

`http://127.0.0.1:8000/agents`

## 9.5 Run the CLI demonstration

In a second terminal:

```bash
uv run python demo_cli.py
```

Expected behavior:

- `sample_bad.py` produces `SEC-001` and `QUAL-001`.
- `sample_fixed.py` produces no findings.
- Both executions are persisted in SQLite.

## 9.6 Configure GitHub Copilot MCP

Create `.vscode/mcp.json` in the workspace.

Example:

```json
{
  "servers": {
    "enterprise-agents": {
      "type": "stdio",
      "command": "/ABSOLUTE/PATH/TO/.venv/bin/python",
      "args": [
        "/ABSOLUTE/PATH/TO/apps/mcp-gateway/mcp_server.py"
      ],
      "env": {
        "PLATFORM_API": "http://127.0.0.1:8000"
      }
    }
  }
}
```

On Windows, use the absolute path to `.venv\\Scripts\\python.exe`.

The Platform API must be running before invoking MCP tools.

The MCP Gateway uses stdout for the MCP protocol. Do not add ordinary print statements to its stdout.

## 9.7 Database configuration

Default database:

`demo.db`

Optional override:

```bash
DEMO_DB=/path/to/demo.db
```

The database is initialized automatically when an execution is recorded or retrieved.

---

# 10. Existing automated tests

The baseline currently contains six tests in `tests/test_demo.py`.

| ID | Test | Expected result |
|---|---|---|
| UT-01 | `test_catalog` | Registry returns `code-review-agent` |
| UT-02 | `test_findings_and_audit` | Both expected findings are returned and execution is persisted |
| UT-03 | `test_fixed` | Fixed sample returns no findings |
| UT-04 | `test_policy` | Unknown user is rejected |
| UT-05 | `test_unknown_agent` | Unknown agent is rejected |
| UT-06 | `test_empty_code` | Empty source code is rejected |

These tests exercise the service logic directly and use a temporary SQLite database.

They are not six end-to-end integration tests.

---

# 11. Integration test specification

The following tests are recommended as validation scenarios for the baseline. They are **not currently implemented in the supplied test suite**.

| ID | Integration scenario | Expected result |
|---|---|---|
| IT-01 | Start FastAPI and call `GET /health` | HTTP 200 and status `ok` |
| IT-02 | Call `GET /agents` through HTTP | Enabled agent is returned |
| IT-03 | Invoke the agent through `POST /executions` | Structured review result is returned |
| IT-04 | Retrieve the resulting execution through HTTP | Persisted execution is returned |
| IT-05 | Invoke an unknown agent through HTTP | HTTP 400 |
| IT-06 | Invoke with an unauthorized user through HTTP | HTTP 403 |
| IT-07 | Invoke with empty source code through HTTP | HTTP 400 |
| IT-08 | Invoke `list_agents` through MCP | Agent list is returned |
| IT-09 | Invoke `invoke_agent` through MCP | Execution result is returned |
| IT-10 | Invoke `get_execution` through MCP | Execution details are returned |
| IT-11 | Disable `QUAL-001` and execute the bad sample | TODO finding is absent |
| IT-12 | Disable mandatory `SEC-001` and execute | Standards validation rejects execution |
| IT-13 | Execute an agent with invalid entrypoint | Execution is rejected |
| IT-14 | Execute an agent that exceeds the timeout | Execution is recorded as failed |
| IT-15 | Verify execution persistence after API restart | Existing record remains retrievable |

The integration test scenarios should be implemented in a later testing increment or added only when explicitly included in the baseline scope.

---

# 12. Acceptance criteria

The baseline is accepted when all the following conditions are satisfied.

## AC-01 — Repository

- The project is available in the `01-baseline` branch.
- The repository contains the documented baseline structure.
- Dependency management uses `pyproject.toml` and `uv.lock`.
- No `requirements.txt` is required.

## AC-02 — API availability

- The Platform API starts successfully.
- `GET /health` returns HTTP 200.
- `GET /agents` returns the enabled Code Review Agent.

## AC-03 — Agent execution

- A valid execution request is accepted.
- The platform resolves the registered agent.
- The agent executes as a separate Python process.
- A structured result is returned.

## AC-04 — Standards

- Enterprise rules are loaded from YAML.
- `SEC-001` is mandatory.
- `QUAL-001` is configurable.
- Disabling the mandatory rule prevents execution.

## AC-05 — Authorization

- The demo identity is accepted.
- An unknown identity is rejected.
- The agent permission is checked before execution.

## AC-06 — Findings

- The bad sample produces `SEC-001` and `QUAL-001`.
- The fixed sample produces no findings.
- Finding line numbers and rule identifiers are returned.

## AC-07 — Audit

- Each execution has a unique identifier.
- Execution details are persisted in SQLite.
- An execution can be retrieved by identifier.
- Unknown execution identifiers return HTTP 404.

## AC-08 — MCP

- The MCP Gateway starts using stdio.
- All three tools are exposed.
- The tools communicate with the Platform API.
- The MCP protocol is not polluted by ordinary stdout output.

## AC-09 — Automated tests

- All six existing tests pass.
- Tests use a temporary database.
- Test execution does not require a persistent developer database.

## AC-10 — Documentation

- Installation instructions are documented.
- API endpoints are documented.
- MCP configuration is documented.
- Known limitations are explicit.

---

# 13. Definition of Done

The baseline increment is considered complete when:

1. All baseline source files are committed to `01-baseline`.
2. The repository structure is consistent with this document.
3. Dependencies can be installed using `uv sync`.
4. The Platform API starts successfully.
5. The Code Review Agent can be invoked through HTTP.
6. The Code Review Agent can be invoked through MCP.
7. The CLI demonstration works without Copilot.
8. The two sample files produce the expected results.
9. Execution history is persisted and retrievable.
10. All six existing automated tests pass.
11. No new functionality has been introduced beyond the agreed baseline.
12. Documentation reflects the actual implementation.
13. Generated files, local databases and Python cache files are excluded from version control.
14. The branch is ready for review and integration.

---

# 14. Security considerations and known limitations

The baseline contains demonstration-level controls only.

| Area | Current behavior | Limitation |
|---|---|---|
| Authentication | Hardcoded demo user | No real identity provider |
| Authorization | Static permission check | No roles or policy engine |
| Agent execution | Python subprocess | No strong sandbox |
| Source input | Maximum 100,000 characters | No comprehensive input inspection |
| Secrets | Demonstrative regex detection | Not a production secret scanner |
| Standards | YAML configuration | No version lifecycle or approval workflow |
| Persistence | Local SQLite | No concurrent distributed architecture |
| Audit | Execution record | No tamper-resistant audit |
| MCP | Local stdio | No remote gateway authentication |
| Repository access | Source code supplied as text | No direct Git repository integration |

**Important:** The MCP tool transmits source code to the Platform API. Only use non-confidential demonstration code with this baseline.

The platform must not be used to execute untrusted or unapproved agent code.

---

# 15. Operational considerations

## 15.1 Configuration

Current configuration is file-based:

- Agent registry: `apps/platform-api/agents.json`
- Agent manifest: `agents/code-review/agent.yaml`
- Enterprise standards: `config/standards/enterprise/rules.yaml`
- API URL for MCP: `PLATFORM_API`
- SQLite database path: `DEMO_DB`

## 15.2 Logging and errors

The current implementation returns structured execution results and handles subprocess failures. It does not yet provide a centralized structured logging system or distributed tracing.

## 15.3 Runtime dependencies

The baseline uses:

- FastAPI for the HTTP API.
- Uvicorn to run the API.
- FastMCP for MCP tools.
- HTTPX for HTTP communication.
- PyYAML for standards configuration.
- Python standard library SQLite and subprocess modules.

---

# 16. Risks and technical debt

The following items are known technical debt, not baseline acceptance failures.

| ID | Risk / technical debt | Future consideration |
|---|---|---|
| TD-01 | Hardcoded demo identity | Integrate real authentication |
| TD-02 | Static authorization logic | Introduce centralized policy engine |
| TD-03 | SQLite persistence | Introduce PostgreSQL |
| TD-04 | Subprocess isolation is limited | Introduce dedicated execution isolation |
| TD-05 | Registry is a JSON file | Introduce persistent agent registry |
| TD-06 | No team ownership enforcement | Introduce team registry |
| TD-07 | No centralized logging | Introduce structured logging and observability |
| TD-08 | No asynchronous execution | Introduce execution manager and queue |
| TD-09 | Basic code matching | Introduce evaluation and quality controls |
| TD-10 | No Git repository integration | Introduce controlled repository access |
| TD-11 | No secret or PII protection pipeline | Introduce input/output guardrails |
| TD-12 | No API or MCP integration test suite | Add automated integration tests |

---

# 17. Baseline component interaction contracts

These contracts are important because future increments must preserve interoperability.

## 17.1 MCP to Platform API

The MCP Gateway communicates with the Platform API over HTTP.

The API URL is configurable using `PLATFORM_API`.

The Gateway exposes three operations: list agents, invoke agent and retrieve execution.

## 17.2 Platform API to Agent

The platform launches the agent as a Python subprocess.

The input payload contains:

```json
{
  "code": "source code",
  "rules": []
}
```

The agent returns JSON containing an execution status and findings.

## 17.3 Platform API to persistence

The platform persists execution metadata and the JSON result in SQLite.

The execution identifier is the reference used to retrieve the record.

## 17.4 Standards to Agent

The platform loads the enterprise rules and passes them to the agent.

The agent only evaluates enabled rules.

---

# 18. Future evolution

The baseline is the starting point for the incremental roadmap. Future increments should extend the existing behavior without unnecessarily breaking the established contracts.

| Increment | Target capability |
|---|---|
| 01 | Baseline demonstrator |
| 02 | Platform API foundation and separation |
| 03 | Dynamic Agent Registry |
| 04 | PostgreSQL persistence |
| 05 | Agent SDK |
| 06 | Agent Executor |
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

The roadmap is a target sequence, not a statement that these capabilities exist in the baseline.

---

# 19. Architecture decision records

The following decisions are established for the baseline.

| ADR | Decision | Rationale |
|---|---|---|
| ADR-001 | Use FastAPI for the Platform API | Lightweight HTTP interface |
| ADR-002 | Use MCP stdio for local Copilot integration | Demonstrates local MCP tool discovery and invocation |
| ADR-003 | Keep agents independent of platform imports | Establishes a process-level contract |
| ADR-004 | Use JSON for agent input/output | Simple language-neutral interface |
| ADR-005 | Use YAML for enterprise standards | Human-readable configuration |
| ADR-006 | Use SQLite for baseline audit persistence | No external database required |
| ADR-007 | Use a Python subprocess for agent execution | Demonstrates independent execution |
| ADR-008 | Keep the baseline local-first | Minimizes infrastructure prerequisites |

---

# 20. Final baseline statement

The Enterprise Agent Platform baseline demonstrates a complete local execution path:

**Developer → GitHub Copilot → MCP Gateway → Platform API → Registry and Policy Validation → Enterprise Standards → Independent Agent → SQLite Audit → Execution Result.**

It establishes the initial technical contracts for agent discovery, invocation, standards application, execution and traceability.

The baseline is intentionally limited. Its purpose is to validate the core interaction model and provide a stable foundation for the next increments.

It is not a production-ready multi-team agent platform and does not yet provide production identity, authorization, isolation, scalability or cloud deployment.
