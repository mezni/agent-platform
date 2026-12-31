class AgentRegistryError(Exception):
    """Base exception for Agent Registry use cases."""


class AgentAlreadyExistsError(AgentRegistryError):
    """Raised when an agent slug is already registered."""


class AgentNotFoundError(AgentRegistryError):
    """Raised when an agent cannot be found."""


class AgentVersionAlreadyExistsError(AgentRegistryError):
    """Raised when an agent version already exists."""


class AgentVersionNotFoundError(AgentRegistryError):
    """Raised when an agent version cannot be found."""
