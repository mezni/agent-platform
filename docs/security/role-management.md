# Role management

## Endpoints

All endpoints are under `/api/v1/identity` and require a bearer access token.

| Method | Path | Required permission |
|---|---|---|
| `GET` | `/users/{user_id}/roles` | `identity:roles:read` |
| `POST` | `/users/{user_id}/roles` | `identity:roles:assign` |
| `DELETE` | `/users/{user_id}/roles/{role}` | `identity:roles:revoke` |

Assign request:

```json
{ "role": "agent_publisher" }
```

The POST operation is idempotent: assigning an existing role leaves the assignment unchanged.

## Responses and errors

- `200`: successful role read, assignment, or revocation.
- `401`: missing or invalid bearer token.
- `403`: authenticated user lacks the required permission.
- `404`: target user or role assignment does not exist.
- `422`: unsupported role.
- `409`: attempting to revoke the last active platform administrator.

## Default provisioning

Registration creates a `developer` role assignment in the same database transaction as the user. A registrant cannot request a privileged role.

## Bootstrap

Create the first administrator using a controlled operator procedure. The current codebase does not yet include a supported bootstrap CLI. Until it is implemented, assign the first `platform_admin` through a reviewed, one-time database operation executed by a trusted operator. Do not expose bootstrap as a public endpoint.

## Transaction and concurrency

`RoleService` flushes but does not commit. The API endpoint owns commit/rollback. PostgreSQL advisory transaction locks serialize role mutations before checking the last-admin invariant and avoid concurrent duplicate-assignment races. This assumes all admin-role mutations go through this service. Restrict direct database writes to trusted migration/operations identities.
