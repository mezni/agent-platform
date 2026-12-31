class AuditError(Exception):
    """Base exception for audit module."""


class InvalidAuditEventError(AuditError):
    """Raised when an audit event is invalid."""


class AuditPersistenceError(AuditError):
    """Raised when an audit event cannot be persisted."""
