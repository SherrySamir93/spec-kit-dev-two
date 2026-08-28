"""Domain exception hierarchy — zero external imports."""


class LLMCallError(Exception):
    """Raised when an LLM API call fails (network, auth, rate-limit, or unexpected response)."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)


class ConfigurationError(Exception):
    """Raised when required configuration is missing or contains an invalid value."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)


class FAQLoadError(Exception):
    """Raised when the FAQ data file cannot be located, opened, or parsed."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)


class EvaluationError(Exception):
    """Raised when the evaluation runner encounters a failure."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)


class VectorStoreError(Exception):
    """Raised when a vector store operation fails."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)


class EmbeddingError(Exception):
    """Raised when an embedding model operation fails."""

    def __init__(self, message: str) -> None:
        """Initialise with a descriptive failure message."""
        super().__init__(message)
