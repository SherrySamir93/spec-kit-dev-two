# Data Model: ChromaDB Setup

**Feature**: 008-chromadb-setup
**Date**: 2026-08-28

---

## Entity: VectorStoreError (domain exception)

A named application-level exception raised for any failure originating from the vector
store layer.

| Attribute | Value |
|---|---|
| Parent class | `Exception` |
| Constructor parameter | `message: str` |
| Module | `teacher_assistant.domain.exceptions` |
| Imports in module | None (zero-import invariant preserved) |

**Invariants**: Follows the same zero-import, single-message pattern as all other
domain exceptions (`LLMCallError`, `FAQLoadError`, etc.).

---

## Configuration: Settings Extension

Two new fields added to the existing `Settings` class in
`infrastructure/config/settings.py`:

| Field | Type | Default | Env Variable | Description |
|---|---|---|---|---|
| `chromadb_path` | `str` | `"data/chromadb"` | `CHROMADB_PATH` | Filesystem path where ChromaDB persists its data |
| `default_collection` | `str` | `"teacher-assistant"` | `DEFAULT_COLLECTION` | Name of the primary collection used for the RAG pipeline |

Both fields load from environment variables via `pydantic-settings` exactly like all
other `Settings` fields. No `.env` migration is required — defaults are used when the
variables are absent.

---

## Infrastructure Component: ChromaDBClient

| Method | Signature | Behaviour |
|---|---|---|
| `__init__` | `(settings: Settings) -> None` | Creates `PersistentClient(path=settings.chromadb_path)`; wraps constructor errors as `VectorStoreError` |
| `get_or_create_collection` | `(name: str) -> chromadb.Collection` | Idempotent — creates or retrieves; wraps SDK errors as `VectorStoreError` |
| `delete_collection` | `(name: str) -> None` | Deletes if present; silent no-op if absent; wraps non-"not found" errors as `VectorStoreError` |
| `list_collections` | `() -> list[str]` | Returns `.name` of each collection; wraps SDK errors as `VectorStoreError` |

---

## Storage Layout

```
data/
└── chromadb/                  ← auto-created by ChromaDB on first PersistentClient call
    └── (ChromaDB internal files)
```

The `data/chromadb/` directory is managed entirely by the ChromaDB library.
Application code MUST NOT read or write to it directly.
