# Implementation Plan: Store and Retrieve Text Embeddings

**Branch**: `009-store-retrieve-embeddings` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/009-store-retrieve-embeddings/spec.md`

## Summary

Add `RetrievalResult` to `domain/models.py`. Extend `ChromaDBClient` with
`add_documents()` (wraps `collection.add()`) and `query()` (wraps `collection.query()`
and converts the raw dict result into `list[RetrievalResult]`). Add
`experiments/chromadb_test.py` using placeholder random embeddings to demonstrate
the full store-and-retrieve pipeline offline. No new external dependencies.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: chromadb>=0.4.0 (installed, v1.5.9), pydantic>=2.0.0,
rich>=13.0.0 — no additions needed

**Storage**: `data/chromadb/` — same persistent local directory from cluster 008

**Testing**: No tests requested; fully testable offline with placeholder embeddings
(random float lists or simple unit vectors)

**Target Platform**: Local development; no network access required

**Project Type**: Infrastructure extension + domain model addition

**Performance Goals**: N/A — offline local ChromaDB; no latency targets

**Constraints**:
- `ChromaDBClient` MUST NOT generate embeddings — callers always supply them
- All chromadb SDK calls MUST remain inside `infrastructure/vector_store/`
- Empty collection query MUST return `[]` without raising
- `n_results` > document count MUST return all available documents without raising

**Scale/Scope**: Offline local store; Phase 2 RAG pipeline foundation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `RetrievalResult` → domain/models.py; `add_documents` + `query` extend existing `ChromaDBClient` in infrastructure/vector_store/ |
| II. Language and Type Safety | ✅ PASS | `add_documents` and `query` fully annotated; `RetrievalResult` Pydantic model with typed fields |
| III. Dependency & Config Management | ✅ PASS | No new dependencies; chromadb already declared |
| IV. Code Quality and Isolation | ✅ PASS | All chromadb SDK calls stay in infrastructure/vector_store/; results converted to domain types before returning |
| V. CLI and Observability | ✅ PASS | Experiment uses `rich.Table` |

No violations.

## Project Structure

### Documentation (this feature)

```text
specs/009-store-retrieve-embeddings/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── store-retrieve-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
src/teacher_assistant/
├── domain/
│   └── models.py                              (MODIFIED: + RetrievalResult)
└── infrastructure/
    └── vector_store/
        └── chromadb_client.py                 (MODIFIED: + add_documents, query)

experiments/
└── chromadb_test.py                           (NEW)
```

**Structure Decision**: Both new methods extend the existing `ChromaDBClient` in the
same file. The domain model follows the established pattern in `models.py`.
