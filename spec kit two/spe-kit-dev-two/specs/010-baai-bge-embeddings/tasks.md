---

description: "Task list for BAAI/BGE Local Embedding Model implementation"
---

# Tasks: BAAI/BGE Local Embedding Model

**Input**: Design documents from `/specs/010-baai-bge-embeddings/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/embedding-api.md](contracts/embedding-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — quickstart steps 1–3 run offline; steps 4–6 require one-time
model download (~130 MB) then run offline on all subsequent executions.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the new `infrastructure/embeddings/` package and add
`sentence-transformers` as a declared dependency. Both tasks are independent.

- [x] T001 Create `src/teacher_assistant/infrastructure/embeddings/__init__.py`
  as an empty file to register the new sub-package
- [x] T002 [P] Add `"sentence-transformers>=2.2.0"` to the `dependencies` list in
  `pyproject.toml` then run `pip install -e .` to install the new dependency

**Checkpoint**: `import sentence_transformers` succeeds before any user story work
begins.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: `EmbeddingError`, `EmbeddingClientInterface`, and the new `Settings`
fields that `BGEEmbeddingClient` depends on. All three tasks touch separate files and
can run in parallel.

**⚠️ CRITICAL**: `BGEEmbeddingClient` imports from all three — none of the user story
tasks can be implemented until this phase is complete.

- [x] T003 Add `EmbeddingError` to `src/teacher_assistant/domain/exceptions.py`
  following the identical pattern as existing exceptions: inherit `Exception`, accept
  `message: str`, call `super().__init__(message)`, zero imports added
- [x] T004 [P] Populate `src/teacher_assistant/domain/interfaces.py` with
  `EmbeddingClientInterface`: add `from abc import ABC, abstractmethod`; define
  `class EmbeddingClientInterface(ABC)` with two `@abstractmethod` stubs:
  `embed(self, text: str) -> list[float]` and
  `embed_batch(self, texts: list[str]) -> list[list[float]]`
- [x] T005 [P] Extend `src/teacher_assistant/infrastructure/config/settings.py` with
  two new fields: `embedding_model: str = "BAAI/bge-small-en-v1.5"` and
  `embedding_device: str = "cpu"`

**Checkpoint**: `EmbeddingError`, `EmbeddingClientInterface`, and both new `Settings`
fields importable offline (quickstart steps 1–2).

---

## Phase 3: User Story 1 — Developer Generates a Single-Text Embedding (Priority: P1) 🎯 MVP

**Goal**: `embed("hello world")` returns a 384-dimensional normalised `list[float]`
without any external API call after the model is loaded.

**Independent Test**: Run quickstart.md steps 3–4 — interface check (offline) and
single embedding (requires model download on first run).

### Implementation for User Story 1

- [x] T006 [US1] Create `src/teacher_assistant/infrastructure/embeddings/bge_client.py`
  with `BGEEmbeddingClient(EmbeddingClientInterface)`:
  `from sentence_transformers import SentenceTransformer` at module level;
  `__init__(self, settings: Settings) -> None` — wrap
  `self._model = SentenceTransformer(settings.embedding_model,
  device=settings.embedding_device)` in try/except → `EmbeddingError`;
  `embed(self, text: str) -> list[float]` — wrap
  `self._model.encode(text, normalize_embeddings=True).tolist()` in try/except →
  `EmbeddingError`;
  import `EmbeddingClientInterface` from `domain.interfaces`,
  `EmbeddingError` from `domain.exceptions`, `Settings` from
  `infrastructure.config.settings`

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md steps 3–4
(step 4 requires one-time model download).

---

## Phase 4: User Story 2 — Developer Generates Batch Embeddings Efficiently (Priority: P2)

**Goal**: `embed_batch(["a", "b", "c"])` returns 3 equal-length vectors in one call;
`embed_batch([])` returns `[]` without calling the model.

**Independent Test**: Run quickstart.md step 5 (requires model, same download as step 4).

### Implementation for User Story 2

- [x] T007 [US2] Add `embed_batch(self, texts: list[str]) -> list[list[float]]`
  to `BGEEmbeddingClient` in
  `src/teacher_assistant/infrastructure/embeddings/bge_client.py`:
  return `[]` immediately when `not texts`; otherwise wrap
  `self._model.encode(texts, normalize_embeddings=True).tolist()` in try/except →
  `EmbeddingError`

**Checkpoint**: User Story 2 independently verifiable — run quickstart.md step 5.

---

## Phase 5: User Story 3 — Calling Code Depends on Interface, Not Concrete Client (Priority: P3)

**Goal**: `BGEEmbeddingClient` is a verified subclass of `EmbeddingClientInterface`;
the interface declares both abstract methods.

US3 is **fully satisfied by T004 + T006** — `EmbeddingClientInterface` is defined in
T004 and `BGEEmbeddingClient` inherits from it in T006. No additional implementation
required.

**Checkpoint**: `issubclass(BGEEmbeddingClient, EmbeddingClientInterface)` is `True`
(quickstart step 3, offline).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T008 [P] Run quickstart.md steps 1–3 (offline) to validate `EmbeddingError`,
  `EmbeddingClientInterface`, `Settings` fields, and `issubclass` check; then run
  steps 4–6 (requires model download on first run) to validate single embed, batch
  embed, and semantic similarity ordering

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: T001 ‖ T002 — different files; start immediately in parallel
- **Foundational (Phase 2)**: T003 ‖ T004 ‖ T005 — all different files; depend only on
  T002 (`sentence-transformers` installed); can run in parallel
- **US1 (Phase 3)**: T006 depends on T001 (package marker), T003, T004, T005
- **US2 (Phase 4)**: T007 extends T006's file — MUST run after T006 (same file)
- **US3 (Phase 5)**: Satisfied by T004 + T006 — no separate task
- **Polish (Phase 6)**: T008 depends on T003–T007

### User Story Dependencies

- **US1 (P1)**: Depends on all Foundational tasks
- **US2 (P2)**: Depends on T006 (same file edit — sequential)
- **US3 (P3)**: Satisfied by T004 + T006

### Parallel Opportunities

```text
# Phase 1 — T001 and T002 modify separate files:
Task T001: Create infrastructure/embeddings/__init__.py
Task T002: Add sentence-transformers to pyproject.toml + pip install

# Phase 2 — T003, T004, T005 modify three separate files:
Task T003: Add EmbeddingError to domain/exceptions.py
Task T004: Populate domain/interfaces.py with EmbeddingClientInterface
Task T005: Extend Settings in infrastructure/config/settings.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 ‖ T002 (parallel) — package + dependency
2. Complete T003 ‖ T004 ‖ T005 (parallel) — exception + interface + settings
3. Complete T006 (BGEEmbeddingClient with embed())
4. **STOP and VALIDATE**: run quickstart.md steps 1–4
5. Continue T007 (US2) → T008 (Polish)

### Full Delivery Order

T001 / T002 (parallel) → T003 / T004 / T005 (parallel) → T006 → T007 → T008
