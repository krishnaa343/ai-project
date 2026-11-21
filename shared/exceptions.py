"""
Custom exceptions for NEXUS domain, validation, and agent execution.
"""

class NexusBaseException(Exception):
    """Base exception for all NEXUS platform errors."""
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigurationError(NexusBaseException):
    """Raised when environment or service configuration is missing or invalid."""
    pass


class AgentExecutionError(NexusBaseException):
    """Raised when an AI agent encounters a fatal execution condition."""
    pass


class OrchestrationError(NexusBaseException):
    """Raised when the workflow graph encounters an unresolvable state."""
    pass


class ResourceLimitExceededError(NexusBaseException):
    """Raised when investigation token or call limits are exceeded."""
    pass


class InvalidBusinessInputError(NexusBaseException):
    """Raised when business parameters fail validation constraints."""
    pass
