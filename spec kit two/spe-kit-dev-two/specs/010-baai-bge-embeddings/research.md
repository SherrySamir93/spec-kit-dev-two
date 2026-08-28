# Research: BAAI/BGE Local Embedding Model

**Feature**: 010-baai-bge-embeddings
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: SentenceTransformer Model Loading

**Decision**: Load the model in `__init__` with
`SentenceTransformer(settings.embedding_model, device=settings.embedding_device)`.
Wrap the constructor in try/except → `EmbeddingError`.

**Rationale**: Failing at construction time (rather than at first `encode()` call)
gives the caller an immediate signal that embedding is unavailable. The `device`
parameter accepts `"cpu"` or `"cuda"` and is forwarded directly to PyTorch — the
`sentence-transformers` library handles all device-management logic.

**Alternatives considered**:
- Lazy loading on first `embed()` call: hides failures; harder to reason about
  startup vs. runtime errors

---

## Decision 2: encode() for Both Single and Batch

**Decision**: Use `model.encode(input, normalize_embeddings=True)` for both
`embed(text: str)` and `embed_batch(texts: list[str])`. The `encode()` method accepts
both a single string and a list of strings.

**Rationale**: The `sentence-transformers` `encode()` method handles both cases
natively. Using a single code path avoids duplication and ensures consistency.
`normalize_embeddings=True` produces unit vectors suitable for cosine similarity
without post-processing.

**Implementation**:
```python
def embed(self, text: str) -> list[float]:
    return self._model.encode(text, normalize_embeddings=True).tolist()

def embed_batch(self, texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return self._model.encode(texts, normalize_embeddings=True).tolist()
```

**Alternatives considered**:
- Calling `embed(t)` in a loop for batch: defeats the batch-efficiency purpose;
  model processes all texts in one optimised forward pass when called with a list

---

## Decision 3: .tolist() for Python List Conversion

**Decision**: Call `.tolist()` on the numpy array returned by `encode()` to convert
it to a plain Python `list[float]` or `list[list[float]]`.

**Rationale**: numpy arrays are not `list` instances and would fail type checks or
JSON serialisation. `.tolist()` is the idiomatic, zero-dependency conversion.

---

## Decision 4: EmbeddingClientInterface Using ABC

**Decision**: Define `EmbeddingClientInterface` in `domain/interfaces.py` using
Python's `abc.ABC` and `@abstractmethod`. This is stdlib — no external imports.

```python
from abc import ABC, abstractmethod

class EmbeddingClientInterface(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]: ...

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]: ...
```

**Rationale**: `ABC` provides a clear interface contract and raises `TypeError` at
instantiation time if any abstract method is not implemented — a better error than a
silent duck-typing mismatch. The domain layer imports only from stdlib (`abc`), which
is consistent with the "zero external dependencies" rule.

**Alternatives considered**:
- `typing.Protocol`: structurally typed; does not enforce at construction time; less
  explicit for this use case

---

## Decision 5: sentence-transformers Version Pin

**Decision**: Add `sentence-transformers>=2.2.0` to `pyproject.toml`.

**Rationale**: v2.2.0 introduced stable `normalize_embeddings` support. The `>=`
lower bound follows the project's established versioning convention and allows
automatic security updates.

---

## Decision 6: EmbeddingError in domain/exceptions.py

**Decision**: Add `EmbeddingError(Exception)` to the existing
`domain/exceptions.py` file, following the identical zero-import pattern as all other
domain exceptions.

**Rationale**: Consistent with `LLMCallError`, `VectorStoreError`, `FAQLoadError`,
etc. Keeps all application exception vocabulary in one file.
