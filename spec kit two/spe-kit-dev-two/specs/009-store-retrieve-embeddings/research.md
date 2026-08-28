# Research: Store and Retrieve Text Embeddings

**Feature**: 009-store-retrieve-embeddings
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: add_documents() — collection.add() Parameters

**Decision**: Retrieve (or create) the collection via `get_or_create_collection(collection_name)`,
then call `collection.add(documents=documents, embeddings=embeddings, ids=ids,
metadatas=metadatas)`. When `metadatas` is `None`, omit the parameter entirely to
let ChromaDB use its default.

**Rationale**: `collection.add()` is the ChromaDB v0.4+ standard write API. Passing
`metadatas=None` explicitly raises a type error in some versions; omitting it is safer
and equivalent to passing an empty metadata list.

**Alternatives considered**:
- `client.get_collection()` + `collection.add()`: would raise if the collection
  doesn't exist; `get_or_create_collection` is more robust and idempotent

---

## Decision 2: query() — Result Structure Navigation

**Decision**: Call `collection.query(query_embeddings=[query_embedding], n_results=n_results)`.
Navigate the result dict as:
- `results["documents"][0]` → list of content strings
- `results["ids"][0]` → list of document IDs
- `results["distances"][0]` → list of distance floats
- `results["metadatas"][0]` → list of metadata dicts (may contain `None` entries)

Zip these four lists together to build one `RetrievalResult` per document. Replace
any `None` metadata entry with `{}`.

**Rationale**: ChromaDB's `query()` returns a dict with plural keys, each containing
a list-of-lists (one inner list per query embedding). Since we always query with a
single embedding, the `[0]` index is always correct. Defensive `None → {}` handling
prevents downstream callers from receiving unexpected `None` metadata.

**Alternatives considered**:
- Returning the raw dict: leaks ChromaDB types into application code; violates
  isolation principle

---

## Decision 3: Empty Collection / n_results > Count

**Decision**: Do not add special handling. ChromaDB returns an empty result when the
collection is empty or when `n_results` exceeds the document count — the method
returns `[]` or a shorter list naturally.

**Rationale**: Tested against chromadb 1.5.9 — both edge cases are handled gracefully
by the SDK without raising. Checking sizes before querying would add unnecessary
overhead and risk TOCTOU races.

---

## Decision 4: Placeholder Embeddings for Experiment Script

**Decision**: Use hand-crafted simple float lists as placeholder embeddings in
`experiments/chromadb_test.py`. Define 5 documents with embeddings that are unit
vectors in a small dimensionality (e.g., 5-dimensional), making it easy to reason
about which documents should be closest to a query.

**Example**:
```python
# 5-dimensional placeholder embeddings
embeddings = [
    [1.0, 0.0, 0.0, 0.0, 0.0],  # doc 1
    [0.9, 0.1, 0.0, 0.0, 0.0],  # doc 2 — close to doc 1
    [0.0, 1.0, 0.0, 0.0, 0.0],  # doc 3
    [0.0, 0.0, 1.0, 0.0, 0.0],  # doc 4
    [0.0, 0.0, 0.0, 1.0, 0.0],  # doc 5
]
# Query embedding close to doc 1 and doc 2
query_embedding = [1.0, 0.0, 0.0, 0.0, 0.0]
```

**Rationale**: Simple unit vectors make distances deterministic and predictable,
which makes the experiment output easy to verify visually without real embeddings.
Using `random` floats would produce non-reproducible results.

---

## Decision 5: RetrievalResult as Pydantic BaseModel

**Decision**: `RetrievalResult` inherits from `BaseModel` with fields:
`document_id: str`, `content: str`, `metadata: dict`, `distance: float`.

**Rationale**: Consistent with all other domain models. `BaseModel` provides field
access by name (satisfying FR-003) and free serialisation for any downstream logging
or evaluation use. The `metadata: dict` field uses a plain `dict` (not `dict[str, Any]`)
to avoid importing `Any` from `typing` unnecessarily.
