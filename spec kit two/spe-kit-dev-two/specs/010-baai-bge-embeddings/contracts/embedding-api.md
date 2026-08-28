# Embedding API Contract

**Feature**: 010-baai-bge-embeddings
**Date**: 2026-08-28
**Contract type**: Abstract interface + concrete implementation

---

## Overview

This cluster introduces `EmbeddingClientInterface` in the domain layer and
`BGEEmbeddingClient` in the infrastructure layer. All callers of embedding
functionality MUST depend on `EmbeddingClientInterface`.

---

## Interface: EmbeddingClientInterface

**Location**: `src/teacher_assistant/domain/interfaces.py`

```python
class EmbeddingClientInterface(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]: ...

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]: ...
```

**Contract**:
- Both methods are abstract — any subclass MUST implement both.
- All returned vectors MUST have the same fixed length.
- `embed_batch([])` MUST return `[]` without raising.
- Callers MUST NOT import or reference `BGEEmbeddingClient` directly.

---

## Class: BGEEmbeddingClient

**Location**: `src/teacher_assistant/infrastructure/embeddings/bge_client.py`

**Constructor**:

```python
BGEEmbeddingClient(settings: Settings) -> None
```

- Loads `settings.embedding_model` on the device `settings.embedding_device`.
- Model download (~130 MB) happens automatically on first run and is cached.
- MUST raise `EmbeddingError` if the model cannot be loaded.
- MUST NOT make any embedding calls at construction time.

---

### Method: embed

```python
def embed(self, text: str) -> list[float]
```

**Contract**:
- Returns a normalised vector of length 384 for `BAAI/bge-small-en-v1.5`.
- Empty string input is accepted — model returns a valid vector.
- MUST raise `EmbeddingError` on any model failure.
- MUST NOT make any network call after the model is loaded.

---

### Method: embed_batch

```python
def embed_batch(self, texts: list[str]) -> list[list[float]]
```

**Contract**:
- Returns one vector per input text in the same order.
- `embed_batch([])` returns `[]` immediately without calling the model.
- All vectors have the same length as a single `embed()` call.
- MUST raise `EmbeddingError` on any model failure.

---

## Breaking-Change Policy

Any change to the `EmbeddingClientInterface` method signatures constitutes a breaking
change. The vector length (384) is model-determined and changes when `embedding_model`
changes — callers MUST NOT hard-code the vector dimension.
