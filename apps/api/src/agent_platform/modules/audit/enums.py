from enum import StrEnum


class AuditEventCategory(StrEnum):
    IDENTITY = "identity"
    AGENT_REGISTRY = "agent_registry"
    AUTHORIZATION = "authorization"
    AGENT_EXECUTION = "agent_execution"
    PLATFORM = "platform"


class AuditEventOutcome(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"


class AuditEventSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class AuditEventType(StrEnum):
    USER_REGISTERED = "user.registered"
    USER_LOGIN = "user.login"
    USER_ROLE_ASSIGNED = "user.role_assigned"
    USER_ROLE_REVOKED = "user.role_revoked"

    ACCESS_GRANTED = "authorization.access_granted"
    ACCESS_DENIED = "authorization.access_denied"

    AGENT_CREATED = "agent.created"
    AGENT_UPDATED = "agent.updated"
    AGENT_VERSION_PUBLISHED = "agent.version_published"
    AGENT_DEPRECATED = "agent.deprecated"
    AGENT_ARCHIVED = "agent.archived"

    AGENT_EXECUTION_STARTED = "agent_execution.started"
    AGENT_EXECUTION_COMPLETED = "agent_execution.completed"
    AGENT_EXECUTION_FAILED = "agent_execution.failed"

    PLATFORM_CONFIGURATION_CHANGED = "platform.configuration_changed"
