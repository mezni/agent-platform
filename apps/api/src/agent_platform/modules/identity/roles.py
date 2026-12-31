from enum import StrEnum


class Role(StrEnum):
    DEVELOPER = "developer"
    AGENT_PUBLISHER = "agent_publisher"
    PLATFORM_ADMIN = "platform_admin"
    AUDITOR = "auditor"


class Permission(StrEnum):
    AGENT_DISCOVER = "agent:discover"
    AGENT_READ = "agent:read"
    AGENT_PUBLISH = "agent:publish"
    AGENT_DEPRECATE = "agent:deprecate"
    AGENT_ARCHIVE = "agent:archive"
    AGENT_EXECUTE = "agent:execute"

    IDENTITY_ROLES_READ = "identity:roles:read"
    IDENTITY_ROLES_ASSIGN = "identity:roles:assign"
    IDENTITY_ROLES_REVOKE = "identity:roles:revoke"

    AUDIT_READ = "audit:read"


ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.DEVELOPER: frozenset(
        {
            Permission.AGENT_DISCOVER,
            Permission.AGENT_READ,
            Permission.AGENT_EXECUTE,
        }
    ),
    Role.AGENT_PUBLISHER: frozenset(
        {
            Permission.AGENT_DISCOVER,
            Permission.AGENT_READ,
            Permission.AGENT_EXECUTE,
            Permission.AGENT_PUBLISH,
            Permission.AGENT_DEPRECATE,
        }
    ),
    Role.PLATFORM_ADMIN: frozenset(
        {
            Permission.AGENT_DISCOVER,
            Permission.AGENT_READ,
            Permission.AGENT_EXECUTE,
            Permission.AGENT_PUBLISH,
            Permission.AGENT_DEPRECATE,
            Permission.AGENT_ARCHIVE,
            Permission.IDENTITY_ROLES_READ,
            Permission.IDENTITY_ROLES_ASSIGN,
            Permission.IDENTITY_ROLES_REVOKE,
        }
    ),
    Role.AUDITOR: frozenset(
        {
            Permission.AGENT_DISCOVER,
            Permission.AGENT_READ,
            Permission.AUDIT_READ,
        }
    ),
}
