"""BGE embedding client — the only module permitted to import sentence-transformers."""

from sentence_transformers import SentenceTransformer

from teacher_assistant.domain.exceptions import EmbeddingError
from teacher_assistant.domain.interfaces import EmbeddingClientInterface
from teacher_assistant.infrastructure.config.settings import Settings


class BGEEmbeddingClient(EmbeddingClientInterface):
    """Produces normalised embedding vectors using a locally-loaded BGE model."""

    def __init__(self, settings: Settings) -> None:
        """Load the embedding model from local cache or download on first run."""
        try:
            self._model = SentenceTransformer(
                settings.embedding_model, device=settings.embedding_device
            )
        except Exception as exc:
            raise EmbeddingError(str(exc)) from exc

    def embed(self, text: str) -> list[float]:
        """Return a 384-dimensional normalised embedding vector for a single text."""
        try:
            return self._model.encode(text, normalize_embeddings=True).tolist()
        except Exception as exc:
            raise EmbeddingError(str(exc)) from exc

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return one normalised embedding vector per input text.

        Returns [] immediately for an empty input list.
        """
        if not texts:
            return []
        try:
            return self._model.encode(texts, normalize_embeddings=True).tolist()
        except Exception as exc:
            raise EmbeddingError(str(exc)) from exc
