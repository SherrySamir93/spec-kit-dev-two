# Store and Retrieve API Contract

**Feature**: 009-store-retrieve-embeddings
**Date**: 2026-08-28
**Contract type**: Python method surface additions to ChromaDBClient

---

## Overview

This cluster adds two methods to the existing `ChromaDBClient` and one new domain
model. All chromadb SDK calls remain within `infrastructure/vector_store/chromadb_client.py`.

---

## Updated Class: ChromaDBClient

**Location**: `src/teacher_assistant/infrastructure/vector_store/chromadb_client.py`

---

### New Method: add_documents

```python
def add_documents(
    self,
    collection_name: str,
    documents: list[str],
    embeddings: list[list[float]],
    ids: list[str],
    metadatas: list[dict] | None = None,
) -> None
```

**Contract**:
- Retrieves or creates the collection named `collection_name` (idempotent).
- Stores all `documents` with their corresponding `embeddings`, `ids`, and optional
  `metadatas` in a single batch call.
- Documents are immediately available for querying after the method returns.
- MUST raise `VectorStoreError` on any SDK failure, including mismatched list lengths.
- When `metadatas` is `None`, no metadata is stored; the SDK default applies.

---

### New Method: query

```python
def query(
    self,
    collection_name: str,
    query_embedding: list[float],
    n_results: int = 5,
) -> list[RetrievalResult]
```

**Contract**:
- Returns up to `n_results` documents most similar to `query_embedding`, ordered by
  ascending distance (most similar first).
- Returns `[]` when the collection is empty — MUST NOT raise.
- Returns all available documents when `n_results` exceeds the collection size —
  MUST NOT raise.
- Each result MUST have `document_id`, `content`, `metadata` (never `None`), and
  `distance` accessible by field name.
- MUST raise `VectorStoreError` on any SDK failure.

---

## New Domain Model: RetrievalResult

**Location**: `src/teacher_assistant/domain/models.py`

```python
class RetrievalResult(BaseModel):
    document_id: str
    content: str
    metadata: dict
    distance: float
```

**Contract**:
- `metadata` is always a `dict`; callers MUST NOT receive `None`.
- `distance` is a non-negative float; lower values indicate higher similarity.
- Results returned by `query()` are ordered by `distance` ascending.

---

## Breaking-Change Policy

Any change to the signatures of `add_documents()` or `query()`, the fields of
`RetrievalResult`, or the no-raise guarantees for empty collections and oversized
`n_results` constitutes a breaking change.
