# Data Model: Store and Retrieve Text Embeddings

**Feature**: 009-store-retrieve-embeddings
**Date**: 2026-08-28

---

## Entity: RetrievalResult

A single result returned from a similarity query against a ChromaDB collection.
Returned as a list by `ChromaDBClient.query()`, ordered from most to least similar
(ascending distance).

| Field | Type | Required | Description |
|---|---|---|---|
| `document_id` | `str` | yes | Unique identifier of the stored document |
| `content` | `str` | yes | Full text content of the document |
| `metadata` | `dict` | yes | Key-value metadata attached at storage time; `{}` when none was stored |
| `distance` | `float` | yes | Similarity distance from the query embedding; lower values indicate higher similarity |

**Invariants**:
- Results in a list are ordered by `distance` ascending (most similar first).
- `metadata` is always a `dict`, never `None`.
- `distance` ≥ 0.0.

---

## ChromaDBClient Extended Methods

### add_documents

```
Inputs
  collection_name: str            — target collection (created if absent)
  documents:       list[str]      — text content of each document
  embeddings:      list[list[float]] — pre-computed embedding vector per document
  ids:             list[str]      — unique identifier per document
  metadatas:       list[dict] | None = None  — optional metadata per document

Output: None
```

**Invariants**:
- `len(documents) == len(embeddings) == len(ids)`.
- If `metadatas` is provided, `len(metadatas) == len(documents)`.
- Mismatched lengths → `VectorStoreError`.

### query

```
Inputs
  collection_name:  str              — collection to query
  query_embedding:  list[float]      — embedding vector representing the query
  n_results:        int = 5          — maximum number of results to return

Output: list[RetrievalResult]
```

**Invariants**:
- Empty collection → `[]` (no exception).
- `n_results` > document count → returns all available documents (no exception).
- Results ordered by `distance` ascending.

---

## Result Structure from ChromaDB (internal)

ChromaDB's `collection.query()` returns a dict; the mapping to `RetrievalResult` is:

| ChromaDB key | Index | Maps to |
|---|---|---|
| `results["ids"][0]` | per element | `RetrievalResult.document_id` |
| `results["documents"][0]` | per element | `RetrievalResult.content` |
| `results["metadatas"][0]` | per element | `RetrievalResult.metadata` (None → `{}`) |
| `results["distances"][0]` | per element | `RetrievalResult.distance` |
