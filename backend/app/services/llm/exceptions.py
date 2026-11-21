from shared.exceptions import NexusBaseException


class LLMError(NexusBaseException):
    """Base exception for LLM service errors."""
    pass


class LLMConfigurationError(LLMError):
    """Raised when an LLM provider is misconfigured or lacks credentials."""
    pass


class LLMTimeoutError(LLMError):
    """Raised when an LLM inference call exceeds timeout limits."""
    pass


class LLMStructuredOutputError(LLMError):
    """Raised when LLM output cannot be parsed or validated against Pydantic schema."""
    pass


class SearchError(NexusBaseException):
    """Base exception for search service errors."""
    pass


class ExtractionError(NexusBaseException):
    """Base exception for webpage extraction errors."""
    pass


class SSRFSecurityError(ExtractionError):
    """Raised when an extraction target resolves to a private, loopback, or unsafe destination."""
    pass
