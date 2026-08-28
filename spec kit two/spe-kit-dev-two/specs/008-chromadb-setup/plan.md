# Implementation Plan: ChromaDB Setup

**Branch**: `008-chromadb-setup` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/008-chromadb-setup/spec.md`

## Summary

Add `chromadb` to `pyproject.toml`. Add `VectorStoreError` to `domain/exceptions.py`.
Extend `Settings` with `chromadb_path` and `default_collection` fields. Create
`infrastructure/vector_store/` as a new sub-package with `ChromaDBClient` wrapping
`chromadb.PersistentClient`. All ChromaDB SDK calls are wrapped in try/except and
re-raised as `VectorStoreError`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `chromadb>=0.4.0` — **NEW**, must be added to `pyproject.toml`

**Storage**: `data/chromadb/` — persistent local directory, auto-created by ChromaDB
on first `PersistentClient` call

**Testing**: No tests requested; all three `ChromaDBClient` methods fully testable
offline with a temporary directory

**Target Platform**: Local development; no network access required

**Project Type**: Infrastructure extension — new vector store sub-package

**Performance Goals**: Collection creation and retrieval MUST complete in under 100ms;
`delete_collection` on a non-existent name MUST also complete in under 100ms

**Constraints**:
- All `chromadb` imports MUST be restricted to `infrastructure/vector_store/`
- `data/chromadb/` directory MUST be created automatically by ChromaDB (no manual
  `mkdir`)
- `delete_collection()` on a non-existent collection MUST be a silent no-op
- No embedding logic, no document loading in this cluster

**Scale/Scope**: Single local collection; Phase 2 RAG foundation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `ChromaDBClient` → infrastructure/vector_store/; `VectorStoreError` → domain/exceptions.py; `Settings` extension → infrastructure/config/ |
| II. Language and Type Safety | ✅ PASS | Full type annotations on all three methods; `VectorStoreError(message: str)` typed |
| III. Dependency & Config Management | ✅ PASS | `chromadb>=0.4.0` added to `pyproject.toml`; path and collection name configurable via Settings with defaults |
| IV. Code Quality and Isolation | ✅ PASS | All `chromadb` imports inside `infrastructure/vector_store/`; all SDK errors caught and re-raised as `VectorStoreError` |
| V. CLI and Observability | ✅ PASS | N/A — no CLI output in this cluster |

No violations.

## Project Structure

### Documentation (this feature)

```text
specs/008-chromadb-setup/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── vector-store-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
pyproject.toml                                 (MODIFIED: + chromadb>=0.4.0)

src/teacher_assistant/
├── domain/
│   └── exceptions.py                          (MODIFIED: + VectorStoreError)
├── infrastructure/
│   ├── config/
│   │   └── settings.py                        (MODIFIED: + chromadb_path, default_collection)
│   └── vector_store/
│       ├── __init__.py                        (NEW: empty package marker)
│       └── chromadb_client.py                 (NEW)
```

**Structure Decision**: `infrastructure/vector_store/` is a new sub-package parallel
to `infrastructure/llm/`, `infrastructure/monitoring/`, and
`infrastructure/evaluation/`, following the same pattern established in prior clusters.
