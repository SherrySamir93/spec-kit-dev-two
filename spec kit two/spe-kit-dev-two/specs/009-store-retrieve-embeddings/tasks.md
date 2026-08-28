---

description: "Task list for Store and Retrieve Text Embeddings implementation"
---

# Tasks: Store and Retrieve Text Embeddings

**Input**: Design documents from `/specs/009-store-retrieve-embeddings/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/store-retrieve-api.md](contracts/store-retrieve-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — all quickstart validation steps run fully offline with
placeholder unit-vector embeddings.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: No new directories or dependencies required — all infrastructure from
cluster 008 is in place. Proceed directly to Foundational.

---

## Phase 2: Foundational (Blocking Prerequisite)

**Purpose**: `RetrievalResult` domain model that both `query()` (US2) and the
experiment script (US3) depend on.

**⚠️ CRITICAL**: `ChromaDBClient.query()` and `experiments/chromadb_test.py` cannot
be implemented until `RetrievalResult` is available.

- [x] T001 Extend `src/teacher_assistant/domain/models.py` with `RetrievalResult`
  as a new Pydantic `BaseModel` appended after the existing models:
  fields: `document_id: str`, `content: str`, `metadata: dict`, `distance: float`;
  no new imports needed — `BaseModel` already imported

**Checkpoint**: `RetrievalResult` importable and constructable (quickstart step 1).

---

## Phase 3: User Story 1 — Developer Stores Documents With Embeddings (Priority: P1) 🎯 MVP

**Goal**: A caller can store a batch of documents with pre-computed embeddings into a
named collection in a single call with optional metadata.

**Independent Test**: Run quickstart.md step 2 — `add_documents()` completes without
error using placeholder unit-vector embeddings (offline).

### Implementation for User Story 1

- [x] T002 [US1] Add `add_documents()` method to `ChromaDBClient` in
  `src/teacher_assistant/infrastructure/vector_store/chromadb_client.py`:
  signature: `add_documents(self, collection_name: str, documents: list[str],
  embeddings: list[list[float]], ids: list[str],
  metadatas: list[dict] | None = None) -> None`;
  call `self.get_or_create_collection(collection_name)` to get the collection;
  if `metadatas` is not `None`: call
  `collection.add(documents=documents, embeddings=embeddings, ids=ids,
  metadatas=metadatas)`;
  else: call `collection.add(documents=documents, embeddings=embeddings, ids=ids)`;
  wrap in try/except and re-raise as `VectorStoreError`

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md step 2
(offline).

---

## Phase 4: User Story 2 — Developer Retrieves Most Similar Documents (Priority: P2)

**Goal**: A caller provides a query embedding and receives an ordered list of
`RetrievalResult` objects, most similar first; empty collection returns `[]`; oversized
`n_results` returns all available.

**Independent Test**: Run quickstart.md steps 3–4 — ordered results with correct
top-1 document and empty-collection no-raise (offline).

### Implementation for User Story 2

- [x] T003 [US2] Add `query()` method to `ChromaDBClient` in
  `src/teacher_assistant/infrastructure/vector_store/chromadb_client.py`:
  signature: `query(self, collection_name: str, query_embedding: list[float],
  n_results: int = 5) -> list[RetrievalResult]`;
  call `self.get_or_create_collection(collection_name)` then
  `raw = collection.query(query_embeddings=[query_embedding], n_results=n_results)`;
  if `raw["documents"][0]` is empty: return `[]`;
  zip `raw["ids"][0]`, `raw["documents"][0]`, `raw["metadatas"][0]`,
  `raw["distances"][0]` into `RetrievalResult` instances replacing any `None`
  metadata with `{}`;
  wrap in try/except and re-raise as `VectorStoreError`;
  add `RetrievalResult` to the imports from `teacher_assistant.domain.models`

**Checkpoint**: User Story 2 independently verifiable — run quickstart.md steps 3–4
(offline).

---

## Phase 5: User Story 3 — Developer Runs a Store-and-Retrieve Experiment (Priority: P3)

**Goal**: A standalone script stores 5 texts with placeholder unit-vector embeddings,
queries for the most similar to a test embedding, and displays results in a rich table.

**Independent Test**: Run `python experiments/chromadb_test.py` (quickstart step 5,
offline).

### Implementation for User Story 3

- [x] T004 [US3] Create `experiments/chromadb_test.py`:
  import `Settings`, `ChromaDBClient`, `Console`, `Table`, `os`, `shutil`;
  define 5 sample texts (educational sentences) and corresponding 5-dimensional
  unit-vector embeddings where each document has a distinct dominant dimension;
  define a query embedding close to one of the stored documents;
  `main() -> None` — set up a temp path under `data/_chromadb_exp`, create
  `ChromaDBClient(Settings())`, call `add_documents()` with all 5 texts, then
  `results = client.query("exp", query_embedding=..., n_results=5)`;
  build `rich.Table` with title `"Store and Retrieve Results"` and columns
  `"Rank"`, `"Content Preview"` (60 chars), `"Distance"`;
  print table via `Console()`;
  clean up the temp directory after printing;
  wrap in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 3 independently verifiable — run
`python experiments/chromadb_test.py` (quickstart step 5).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T005 [P] Run quickstart.md steps 1–4 (offline) to validate `RetrievalResult`
  construction, `add_documents`, ordered `query` results, and empty-collection no-raise;
  then run `python experiments/chromadb_test.py` (step 5) to confirm the table renders

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 — no dependencies; start immediately
- **US1 (Phase 3)**: T002 depends on T001 (imports `RetrievalResult` via `query`) and
  on the existing `ChromaDBClient`; independent of T003
- **US2 (Phase 4)**: T003 depends on T001 (`RetrievalResult`) — can start in parallel
  with T002 (different method additions, same file — must run sequentially if in the
  same file; see note below)
- **US3 (Phase 5)**: T004 depends on T002 + T003 (calls both methods)
- **Polish (Phase 6)**: T005 depends on T001–T004

### File-sharing note for T002 and T003

Both T002 and T003 add methods to `chromadb_client.py`. They MUST run sequentially
(T002 first, then T003) to avoid conflicting edits to the same file.

### User Story Dependencies

- **US1 (P1)**: Depends on T001 (RetrievalResult import chain) — independent of US2
- **US2 (P2)**: Depends on T001 — independent of US1 (different method)
- **US3 (P3)**: Depends on T002 + T003

---

## Parallel Opportunities

```text
# T001 is foundational and short — complete first.
# T002 and T003 modify the same file — run sequentially.
# T004 (experiment script) starts immediately after T002 + T003.
# T005 (polish) can be prepared in parallel with T004.
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 (RetrievalResult — Foundational)
2. Complete T002 (add_documents — US1)
3. **STOP and VALIDATE**: run quickstart.md steps 1–2 (offline)
4. Continue T003 (US2) → T004 (US3) → T005 (Polish)

### Full Delivery Order

T001 → T002 → T003 → T004 → T005
