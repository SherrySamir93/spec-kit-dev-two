---

description: "Task list for ChromaDB Setup implementation"
---

# Tasks: ChromaDB Setup

**Input**: Design documents from `/specs/008-chromadb-setup/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/vector-store-api.md](contracts/vector-store-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — all quickstart validation steps run fully offline.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the new `infrastructure/vector_store/` package and add `chromadb`
as a declared dependency. Both tasks touch separate files and can run in parallel.

- [x] T001 Create `src/teacher_assistant/infrastructure/vector_store/__init__.py`
  as an empty file to register the new sub-package
- [x] T002 [P] Add `"chromadb>=0.4.0"` to the `dependencies` list in `pyproject.toml`
  then run `pip install -e .` to install the new dependency

**Checkpoint**: `import chromadb` succeeds in the project environment before any user
story work begins.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: `VectorStoreError` and the new `Settings` fields that `ChromaDBClient`
depends on. Both tasks touch separate files and can run in parallel.

**⚠️ CRITICAL**: `ChromaDBClient` imports `VectorStoreError` and `Settings` —
neither user story can be verified until both T003 and T004 are complete.

- [x] T003 Add `VectorStoreError` to `src/teacher_assistant/domain/exceptions.py`
  following the exact same pattern as the existing exceptions: inherit from `Exception`,
  accept `message: str`, call `super().__init__(message)`, zero imports added
- [x] T004 [P] Extend `src/teacher_assistant/infrastructure/config/settings.py` with
  two new fields: `chromadb_path: str = "data/chromadb"` and
  `default_collection: str = "teacher-assistant"`

**Checkpoint**: `VectorStoreError` importable; `Settings().chromadb_path == "data/chromadb"`
and `Settings().default_collection == "teacher-assistant"` (quickstart steps 1–2).

---

## Phase 3: User Story 1 — Developer Creates and Retrieves a Named Collection (Priority: P1) 🎯 MVP

**Goal**: A developer can create a named collection idempotently, list all collections,
and delete one — all against a local persistent ChromaDB instance, fully offline.

**Independent Test**: Run quickstart.md steps 3–5 with a temporary directory.

### Implementation for User Story 1

- [x] T005 [US1] Create `src/teacher_assistant/infrastructure/vector_store/chromadb_client.py`
  with `ChromaDBClient`:
  `import chromadb` at module level;
  `__init__(self, settings: Settings) -> None` — wrap
  `self._client = chromadb.PersistentClient(path=settings.chromadb_path)` in
  try/except, re-raise as `VectorStoreError`;
  `get_or_create_collection(self, name: str) -> chromadb.Collection` — wrap
  `self._client.get_or_create_collection(name=name)` in try/except, re-raise as
  `VectorStoreError`;
  `delete_collection(self, name: str) -> None` — wrap
  `self._client.delete_collection(name)` in try/except: if the exception message
  contains `"does not exist"`, `"not found"`, or `"no collection"` (case-insensitive)
  return silently; otherwise re-raise as `VectorStoreError`;
  `list_collections(self) -> list[str]` — wrap
  `self._client.list_collections()` in try/except, normalise result to
  `[c.name if hasattr(c, "name") else str(c) for c in cols]` to handle both older and
  newer chromadb API versions, re-raise any exception as `VectorStoreError`

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md steps 3–5
(offline with `tempfile.TemporaryDirectory()`).

---

## Phase 4: User Story 2 — Vector Store Errors Surfaced as Named Exceptions (Priority: P2)

**Goal**: `VectorStoreError` is the sole exception type callers receive from any
`ChromaDBClient` operation failure.

US2 is **fully satisfied by T003 + T005**. `VectorStoreError` is defined in T003 and
every `ChromaDBClient` method wraps its SDK call in T005. No additional implementation
is required.

**Checkpoint**: Verified by quickstart steps 1 (VectorStoreError construction) and
step 3 (client init — construction errors wrapped).

---

## Phase 5: Polish & Cross-Cutting Concerns

- [x] T006 [P] Run all 5 steps in `specs/008-chromadb-setup/quickstart.md` (all fully
  offline using `tempfile.TemporaryDirectory()`) to validate `VectorStoreError`,
  `Settings` fields, collection creation, idempotent create + list, and
  delete/no-op behaviour

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: T001 ‖ T002 — different files; start immediately in parallel
- **Foundational (Phase 2)**: T003 ‖ T004 — different files; depend only on T002
  (`chromadb` must be installed before T003/T004 can be tested, though T003/T004
  themselves don't import chromadb); can start after T002 succeeds
- **US1 (Phase 3)**: T005 depends on T001 (package marker), T003 (`VectorStoreError`),
  T004 (`Settings`)
- **Polish (Phase 5)**: T006 depends on T003, T004, T005

### User Story Dependencies

- **US1 (P1)**: Depends on T001 + T002 + T003 + T004 — no dependency on US2
- **US2 (P2)**: Fully satisfied by T003 + T005 — no separate implementation task

---

## Parallel Opportunities

```text
# Phase 1 — T001 and T002 modify separate files:
Task T001: Create infrastructure/vector_store/__init__.py
Task T002: Add chromadb to pyproject.toml + pip install -e .

# Phase 2 — T003 and T004 modify separate files:
Task T003: Add VectorStoreError to domain/exceptions.py
Task T004: Extend Settings in infrastructure/config/settings.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 ‖ T002 (parallel) — package + dependency
2. Complete T003 ‖ T004 (parallel) — exception + settings
3. Complete T005 (ChromaDBClient)
4. **STOP and VALIDATE**: run quickstart.md steps 1–5 (all offline)
5. Complete T006 (Polish)

### Full Delivery Order

T001 / T002 (parallel) → T003 / T004 (parallel) → T005 → T006
