# Data Model: BAAI/BGE Local Embedding Model

**Feature**: 010-baai-bge-embeddings
**Date**: 2026-08-28

---

## Domain Entity: EmbeddingClientInterface

An abstract contract in the domain layer that defines the embedding capability.
Callers depend on this interface rather than the concrete client.

**Location**: `src/teacher_assistant/domain/interfaces.py`

| Method | Signature | Contract |
|---|---|---|
| `embed` | `(text: str) -> list[float]` | Returns a normalised embedding vector for a single text string |
| `embed_batch` | `(texts: list[str]) -> list[list[float]]` | Returns one normalised embedding vector per input text, in the same order |

**Invariants**:
- All returned vectors have the same fixed length (determined by the underlying model).
- Vectors are normalised (unit length) for cosine similarity use.
- `embed_batch([])` returns `[]` without raising.

---

## Infrastructure Component: BGEEmbeddingClient

Concrete implementation of `EmbeddingClientInterface` using the
`BAAI/bge-small-en-v1.5` model loaded locally via `sentence-transformers`.

**Location**: `src/teacher_assistant/infrastructure/embeddings/bge_client.py`

| Method | Notes |
|---|---|
| `__init__(settings: Settings)` | Loads the model at construction; raises `EmbeddingError` on failure |
| `embed(text: str) -> list[float]` | Single-text embedding; calls `model.encode()` with normalisation |
| `embed_batch(texts: list[str]) -> list[list[float]]` | Batch embedding; returns `[]` for empty input |

---

## Configuration: Settings Extension

Two new fields added to `Settings`:

| Field | Type | Default | Env Variable | Description |
|---|---|---|---|---|
| `embedding_model` | `str` | `"BAAI/bge-small-en-v1.5"` | `EMBEDDING_MODEL` | HuggingFace model identifier |
| `embedding_device` | `str` | `"cpu"` | `EMBEDDING_DEVICE` | Compute device: `"cpu"` or `"cuda"` |

---

## Domain Exception: EmbeddingError

| Attribute | Value |
|---|---|
| Parent class | `Exception` |
| Constructor | `message: str` |
| Module | `teacher_assistant.domain.exceptions` |
| Imports | None (zero-import invariant preserved) |

---

## Model Properties (BAAI/bge-small-en-v1.5)

| Property | Value |
|---|---|
| Vector dimensions | 384 |
| Normalised output | Yes (when `normalize_embeddings=True`) |
| First-run download | ~130 MB (cached to `~/.cache/huggingface/`) |
| Subsequent runs | Fully offline |
