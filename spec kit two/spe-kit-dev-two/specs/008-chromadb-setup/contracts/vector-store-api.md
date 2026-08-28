# Vector Store API Contract

**Feature**: 008-chromadb-setup
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

`ChromaDBClient` is the sole component permitted to import and use the ChromaDB SDK.
All other layers interact with the vector store exclusively through this class.

---

## Class: ChromaDBClient

**Location**: `src/teacher_assistant/infrastructure/vector_store/chromadb_client.py`

**Constructor**:

```python
ChromaDBClient(settings: Settings) -> None
```

- Creates a `chromadb.PersistentClient` at `settings.chromadb_path`.
- The storage directory is created automatically by ChromaDB if it does not exist.
- MUST raise `VectorStoreError` if the client cannot be initialised (e.g., permission
  error, invalid path).
- MUST NOT make any network calls.

---

### Method: get_or_create_collection

```python
def get_or_create_collection(self, name: str) -> chromadb.Collection
```

**Contract**:
- Creates a new collection named `name` if one does not exist.
- Returns the existing collection if one with that name already exists.
- The operation is **idempotent** — calling it twice with the same name returns the
  same collection without raising.
- MUST raise `VectorStoreError` on any SDK failure other than "already exists".

---

### Method: delete_collection

```python
def delete_collection(self, name: str) -> None
```

**Contract**:
- Deletes the collection named `name`.
- If no collection with that name exists, the method MUST return without raising —
  delete is a **silent no-op** for non-existent collections.
- MUST raise `VectorStoreError` for any failure other than "collection not found".

---

### Method: list_collections

```python
def list_collections(self) -> list[str]
```

**Contract**:
- Returns a list of the names of all existing collections as plain strings.
- Returns an empty list when no collections exist.
- MUST NOT return ChromaDB internal objects — only `str` values.
- MUST raise `VectorStoreError` on any SDK failure.

---

## Breaking-Change Policy

Any change to method signatures, return types, or exception types in this contract
constitutes a breaking change. The sentinel behaviour of `delete_collection()` (no-op
on missing) and `get_or_create_collection()` (idempotent) are part of the contract.
