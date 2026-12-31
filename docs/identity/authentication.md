# Identity — local authentication and API keys

## Scope

This increment provides local email/password registration and login for the demo, short-lived JWT access tokens for the portal API, and personal API keys for MCP clients. It does not implement enterprise SSO/OIDC, refresh tokens, team-level authorization, or production account recovery.

## Components

- `users`: internal user identity and active state.
- `user_credentials`: Argon2id password hashes (via `pwdlib`).
- `api_keys`: API key metadata and HMAC-SHA256 digest; raw credentials are never persisted.
- Identity API: register, login, current-user-protected key listing, key creation and revocation.
- MCP Gateway: validates the bearer API key through the API's internal verification endpoint before accepting MCP traffic.

## Security properties

- Passwords are hashed with Argon2id using the recommended `pwdlib` configuration.
- API keys are generated using a cryptographically secure random generator and prefixed with `ap_live_`.
- Only an HMAC-SHA256 digest, keyed by `API_KEY_PEPPER`, is stored for API keys.
- The raw API key is returned only once at creation.
- API keys can be revoked; their last-use timestamp is updated on successful validation.
- JWT, API-key pepper, and internal service secrets must be independent, random values outside local development.
- Never log Authorization headers, raw API keys, or passwords.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/identity/register` | Create local user and return access token |
| POST | `/api/v1/identity/login` | Authenticate and return access token |
| GET | `/api/v1/identity/me` | Get current user |
| GET | `/api/v1/identity/api-keys` | List current user's keys |
| POST | `/api/v1/identity/api-keys` | Create a key (raw value returned once) |
| DELETE | `/api/v1/identity/api-keys/{id}` | Revoke a key |
| POST | `/api/v1/identity/internal/auth/verify-api-key` | Internal Gateway-only key verification |

The internal endpoint requires `X-Internal-Secret` and must not be exposed as a public integration contract.

## Local setup

```bash
cp .env.example .env
# Replace JWT_SECRET, API_KEY_PEPPER and INTERNAL_SERVICE_SECRET with separate random values.
uv sync
uv run --project apps/api alembic -c apps/api/alembic.ini upgrade head
uv run --project apps/api uvicorn agent_platform.main:app --reload --app-dir apps/api/src
```

For a local environment, generate independent secrets with:

```bash
openssl rand -hex 32
openssl rand -hex 32
openssl rand -hex 32
```

## Demo limitation

The first registered account is not automatically an administrator; there is no role model or approval workflow yet. Registration is open for local demonstration only and must be disabled or replaced by controlled provisioning before shared deployment. Access tokens are short-lived and the portal stores them in `sessionStorage`; this is a demo trade-off, not the recommended final enterprise browser session design.
