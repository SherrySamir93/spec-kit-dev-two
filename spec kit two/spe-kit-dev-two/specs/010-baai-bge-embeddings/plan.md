# Implementation Plan: BAAI/BGE Local Embedding Model

**Branch**: `010-baai-bge-embeddings` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/010-baai-bge-embeddings/spec.md`

## Summary

Add `sentence-transformers` to `pyproject.toml`. Add `EmbeddingError` to
`domain/exceptions.py`. Populate `domain/interfaces.py` with `EmbeddingClientInterface`
(abstract `embed()` and `embed_batch()` methods). Extend `Settings` with
`embedding_model` and `embedding_device` fields. Create
`infrastructure/embeddings/bge_client.py` with `BGEEmbeddingClient` that loads
`BAAI/bge-small-en-v1.5` via `SentenceTransformer` and produces normalised embedding
vectors. All `sentence-transformers` imports stay within `infrastructure/embeddings/`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: `sentence-transformers` — **NEW**, must be added to
`pyproject.toml`; all other deps already present

**Storage**: N/A — model cached in `~/.cache/` by HuggingFace Hub

**Testing**: Requires model download (~130 MB on first run); all subsequent runs are
fully offline

**Target Platform**: Local CPU (default); `embedding_device` setting enables CUDA

**Project Type**: Infrastructure extension + domain interface definition

**Performance Goals**: Batch embedding preferred over repeated single calls; no
latency targets imposed

**Constraints**:
- All `sentence_transformers` imports MUST be inside `infrastructure/embeddings/`
- `BGEEmbeddingClient.__init__` MUST raise `EmbeddingError` if model loading fails
- `embed_batch([])` MUST return `[]` without calling the model
- `normalize_embeddings=True` MUST be used for cosine-similarity-ready vectors

**Scale/Scope**: Single local model; Phase 2 RAG embedding pipeline

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `EmbeddingClientInterface` → domain/interfaces.py; `EmbeddingError` → domain/exceptions.py; `BGEEmbeddingClient` → infrastructure/embeddings/ |
| II. Language and Type Safety | ✅ PASS | `ABC` + `@abstractmethod` for interface; full annotations on `embed(str) -> list[float]` and `embed_batch(list[str]) -> list[list[float]]` |
| III. Dependency & Config Management | ✅ PASS | `sentence-transformers` added to `pyproject.toml`; model name + device in `Settings` with defaults |
| IV. Code Quality and Isolation | ✅ PASS | `sentence_transformers` imports confined to `infrastructure/embeddings/`; `EmbeddingError` raised at boundary; callers depend on interface |
| V. CLI and Observability | ✅ PASS | N/A — no CLI output in this cluster |

No violations. This cluster **fulfils** the constitution's dependency-injection rule for the embedding component — callers now use `EmbeddingClientInterface`, not the concrete class.

## Project Structure

### Documentation (this feature)

```text
specs/010-baai-bge-embeddings/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── embedding-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
pyproject.toml                                 (MODIFIED: + sentence-transformers)

src/teacher_assistant/
├── domain/
│   ├── exceptions.py                          (MODIFIED: + EmbeddingError)
│   └── interfaces.py                          (MODIFIED: + EmbeddingClientInterface)
└── infrastructure/
    ├── config/
    │   └── settings.py                        (MODIFIED: + embedding_model, embedding_device)
    └── embeddings/
        ├── __init__.py                        (NEW: empty package marker)
        └── bge_client.py                      (NEW)
```

**Structure Decision**: `infrastructure/embeddings/` is a new sub-package alongside
`infrastructure/llm/`, `infrastructure/vector_store/`, etc. The domain interface sits
in the existing `domain/interfaces.py` (scaffold created it empty).
