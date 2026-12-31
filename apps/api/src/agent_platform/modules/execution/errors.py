class ExecutionError(Exception):
    """Base execution error."""


class ExecutionNotFoundError(ExecutionError):
    """Requested execution does not exist."""


class AgentNotExecutableError(ExecutionError):
    """Agent is not available for execution."""


class RuntimeUnavailableError(ExecutionError):
    """No runtime adapter is configured for the agent."""
