# Research: ChromaDB Setup

**Feature**: 008-chromadb-setup
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: chromadb Version Pin

**Decision**: Add `chromadb>=0.4.0` to `pyproject.toml` dependencies.

**Rationale**: v0.4.0 introduced `PersistentClient` as the stable API for local
persistent storage (replacing the older `Client` with `Settings`). The `>=0.4.0`
lower bound ensures `PersistentClient(path=...)` is available. An upper bound is
omitted per the project's `>=` versioning strategy established in cluster 001.

**Alternatives considered**:
- `chromadb>=0.5.0`: Safer but unnecessarily restrictive; 0.4.x is stable for local
  persistence
- Exact pin (`chromadb==x.y.z`): Prevents security updates; not consistent with
  project convention

---

## Decision 2: PersistentClient Initialisation

**Decision**: Create `chromadb.PersistentClient(path=settings.chromadb_path)` once
in `ChromaDBClient.__init__()` and store as `self._client`. Wrap the constructor
call in a try/except to surface initialisation failures as `VectorStoreError`.

**Rationale**: `PersistentClient` is the correct API for a local filesystem-backed
store. Storing the client as an instance attribute avoids re-connecting on every
method call. Wrapping the constructor ensures that directory permission errors are
surfaced as `VectorStoreError` rather than raw `chromadb` or OS exceptions.

**Alternatives considered**:
- `chromadb.Client()` (in-memory): Loses persistence between runs — not suitable
- `chromadb.HttpClient(...)`: Remote server; out of scope per spec

---

## Decision 3: delete_collection() No-Op on Missing Collection

**Decision**: Wrap `self._client.delete_collection(name)` in a try/except. Catch the
exception raised when the collection does not exist (`chromadb.errors.InvalidCollectionException`
or a `ValueError` depending on the version) and silently ignore it. Re-raise all
other exceptions as `VectorStoreError`.

**Rationale**: The spec requires delete on a non-existent collection to be a silent
no-op. Since chromadb raises when the collection is missing (rather than returning
gracefully), we must catch the "not found" signal. Using a broad `except Exception`
then inspecting the message is fragile; instead, we catch the collection-not-found
exception specifically and fall back to a broad catch for other errors.

**Implementation pattern**:
```python
try:
    self._client.delete_collection(name)
except Exception as exc:
    # Treat "collection not found" as a no-op; re-raise everything else
    msg = str(exc).lower()
    if "does not exist" in msg or "not found" in msg or "no collection" in msg:
        return
    raise VectorStoreError(str(exc)) from exc
```

**Alternatives considered**:
- Check `list_collections()` before deleting: Two operations instead of one; TOCTOU
  race in concurrent contexts
- Catch specific exception class: Version-dependent class names make this brittle

---

## Decision 4: list_collections() Return Type

**Decision**: Return `list[str]` — collect the `.name` attribute from each collection
object returned by `self._client.list_collections()`.

**Rationale**: The spec contract specifies `list[str]`. ChromaDB's `list_collections()`
returns a list of `Collection` objects (or strings in newer versions); normalising to
`list[str]` insulates callers from the internal type.

**Alternatives considered**:
- Return raw `Collection` objects: Leaks ChromaDB types outside the infrastructure
  boundary; violates the isolation principle

---

## Decision 5: VectorStoreError in domain/exceptions.py

**Decision**: Add `VectorStoreError(Exception)` to the existing `domain/exceptions.py`,
following the exact same pattern as `LLMCallError`, `FAQLoadError`, etc. — single
`message: str` parameter, `super().__init__(message)`, zero imports.

**Rationale**: All application-level domain exceptions live in this file. Adding
`VectorStoreError` here is consistent, keeps the exception vocabulary centralised,
and maintains the zero-imports invariant of the domain exceptions module.

---

## Decision 6: Settings Extension

**Decision**: Add two new optional fields to `Settings` in
`infrastructure/config/settings.py`:
- `chromadb_path: str = "data/chromadb"`
- `default_collection: str = "teacher-assistant"`

**Rationale**: Both fields have sensible defaults matching the spec. They are
overridable via `CHROMADB_PATH` and `DEFAULT_COLLECTION` environment variables,
consistent with all other settings. No migration of existing `.env` files is needed
since both have defaults.
