# Role-based access control

## Enforcement

Authentication identifies the active user through the bearer-token dependency. Authorization loads the user's current role assignments from `user_roles` for each protected request and resolves permissions through the central role-to-permission map.

The API is the security boundary. Portal visibility and VS Code client behavior are convenience features only; neither grants access.

## Roles

| Role | Purpose |
|---|---|
| `developer` | Discover and read published agents |
| `agent_publisher` | Discover/read agents, publish versions, and deprecate agents |
| `platform_admin` | Manage agent lifecycle and user-role assignments |
| `auditor` | Discover/read agents and receive the `audit:read` permission |

Permissions are additive when a user has multiple roles. Unknown role values grant no permissions.

## Protected operations

| Permission | Operation |
|---|---|
| `agent:discover` | List published agents |
| `agent:read` | Read published agent definitions and versions |
| `agent:publish` | Publish an agent version |
| `agent:deprecate` | Deprecate an agent |
| `agent:archive` | Archive an agent |
| `identity:roles:read` | Read a user's roles |
| `identity:roles:assign` | Assign a role |
| `identity:roles:revoke` | Revoke a role |
| `audit:read` | Read audit events (audit API is a later increment) |

## Operational notes

- New registrations receive only `developer`.
- Role-management endpoints are protected by role-management permissions.
- Role changes are read from the database on subsequent requests; no long-lived role claims are embedded in JWTs.
- PostgreSQL transaction-scoped advisory locking serializes role assignment/revocation operations.
- Keep at least two active platform administrators in operational practice.
