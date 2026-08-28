"""Abstract base classes for domain interfaces."""

from abc import ABC, abstractmethod


class EmbeddingClientInterface(ABC):
    """Contract for embedding clients — callers depend on this, not concrete implementations."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Return a normalised embedding vector for a single text string."""

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return one normalised embedding vector per input text, in the same order."""
