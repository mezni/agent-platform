# Roles and permissions

The role catalogue is defined in `identity/roles.py`; permission evaluation is in `identity/permissions.py`.

| Role | Discover | Read | Execute | Publish | Deprecate | Archive | Manage roles | Audit read |
|---|---:|---:|---:|---:|---:|---:|---:|
| `developer` | Yes | Yes | Yes | No | No | No | No | No |
| `agent_publisher` | Yes | Yes | Yes | Yes | Yes | No | No | No |
| `platform_admin` | Yes | Yes | Yes | Yes | Yes | Yes | Yes | No |
| `auditor` | Yes | Yes | No | No | No | No | No | Yes |

`platform_admin` currently has no `audit:read` grant in the role map. Grant it explicitly if administrators should also inspect audit records; do not assume administrative status implies auditor access.
