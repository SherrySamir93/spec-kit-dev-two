---

description: "Task list for LangSmith Observability implementation"
---

# Tasks: LangSmith Observability

**Input**: Design documents from `/specs/005-observability/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/tracing-api.md](contracts/tracing-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — not requested in the feature specification; quickstart
validation steps serve as acceptance verification.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: No new directory structure required — `infrastructure/monitoring/` already
exists from the scaffold cluster. Proceed directly to Foundational.

---

## Phase 2: Foundational (Blocking Prerequisite)

**Purpose**: Create `configure_langsmith()` — the function both CLI entry points (US2)
and the verification script (US3) depend on.

**⚠️ CRITICAL**: T003, T004 (US2) and T005 (US3) cannot be completed until T001 exists.

- [x] T001 Create `src/teacher_assistant/infrastructure/monitoring/langsmith_tracer.py`
  with a single public function `configure_langsmith(settings: Settings) -> None`:
  import `os` and `Settings` from `teacher_assistant.infrastructure.config.settings`;
  if `not settings.langsmith_api_key` (covers `None` and `""`): return immediately;
  otherwise set `os.environ["LANGCHAIN_TRACING_V2"] = "true"`,
  `os.environ["LANGCHAIN_API_KEY"] = settings.langsmith_api_key`,
  `os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project`

**Checkpoint**: `configure_langsmith` importable; calling it with a falsy API key
sets no env vars; calling it with a real key sets all three.

---

## Phase 3: User Story 1 — LLM Calls Are Visible in the Dashboard (Priority: P1) 🎯 MVP

**Goal**: Every LLM call produces a named trace entry in LangSmith when a valid API key
is configured; the method signatures and return types are unchanged.

**Independent Test**: Run quickstart.md steps 3–4 offline (decorator presence check);
step 5 with live keys confirms traces appear in the dashboard.

### Implementation for User Story 1

- [x] T002 [US1] Add `@traceable` decorators to three methods in
  `src/teacher_assistant/infrastructure/llm/openai_client.py`:
  add `from langsmith import traceable` to the existing imports;
  decorate `complete()` with `@traceable(name="openai-complete")`;
  decorate `stream_complete()` with `@traceable(name="openai-stream")`;
  decorate `complete_structured()` with `@traceable(name="openai-structured")`;
  no changes to method signatures, bodies, or return types

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md step 4
(decorator callable check); confirm traces with live keys (step 5).

---

## Phase 4: User Story 2 — Tracing Is Active From Application Startup (Priority: P2)

**Goal**: Both CLI entry points configure tracing before the first LLM call; absence
of a LangSmith key causes no error.

**Independent Test**: Run quickstart.md steps 2–3 (env-var set/not-set checks).
Start either CLI without a LangSmith key and confirm it runs normally.

### Implementation for User Story 2

- [x] T003 [US2] Update `src/teacher_assistant/main.py`:
  add `from teacher_assistant.infrastructure.monitoring.langsmith_tracer import
  configure_langsmith` to the imports;
  call `configure_langsmith(settings)` immediately after `settings = Settings()` and
  before `client = OpenAIClient(settings)`
- [x] T004 [P] [US2] Update `src/teacher_assistant/main_stream.py`:
  add `from teacher_assistant.infrastructure.monitoring.langsmith_tracer import
  configure_langsmith` to the imports;
  call `configure_langsmith(settings)` immediately after `settings = Settings()` and
  before `client = OpenAIClient(settings)`

**Checkpoint**: User Story 2 independently verifiable — run quickstart.md steps 2–3
offline; start both CLIs without a LangSmith key and confirm zero errors.

---

## Phase 5: User Story 3 — Developer Verifies Tracing With a Dedicated Script (Priority: P3)

**Goal**: A developer can run one command to trigger traced LLM calls and receive
actionable instructions for confirming the traces in the LangSmith dashboard.

**Independent Test**: Run `python experiments/langsmith_verify.py` with live API keys
(quickstart.md step 5) — script completes, prints dashboard URL and trace names.

### Implementation for User Story 3

- [x] T005 [US3] Create `experiments/langsmith_verify.py`:
  import `Settings`, `OpenAIClient`, `AnswerQuestionUseCase`, `StudentQuestion`,
  `configure_langsmith`, `Console`;
  `main() -> None` — call `configure_langsmith(settings)`;
  run 3 sample questions through `AnswerQuestionUseCase` (one per call to exercise
  the trace pipeline);
  print with `console.print()`:
  `f"Open https://smith.langchain.com and check project: {settings.langsmith_project}"`,
  then a list of expected trace names: `openai-complete`, `openai-stream` (note: stream
  not exercised by use case — add one direct `client.stream_complete()` call for
  completeness), `openai-structured`;
  wrap in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 3 independently verifiable — run
`python experiments/langsmith_verify.py` with live keys (quickstart.md step 5).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T006 [P] Run quickstart.md steps 1–4 (offline) to validate the complete
  observability feature without requiring live API keys; confirm step 1 import, step 2
  no-key env-var check, step 3 with-key env-var check, step 4 decorator callable check

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 — no dependencies; start immediately
- **US1 (Phase 3)**: T002 depends only on the `langsmith` package being installed
  (already in `pyproject.toml`) — independent of T001
- **US2 (Phase 4)**: T003 and T004 depend on T001 (import `configure_langsmith`);
  T003 and T004 can run in parallel — different files
- **US3 (Phase 5)**: T005 depends on T001 and T002
- **Polish (Phase 6)**: T006 depends on T001, T002, T003, T004 complete

### User Story Dependencies

- **US1 (P1)**: Depends on `langsmith` package only — independent of T001
- **US2 (P2)**: Depends on T001 (`configure_langsmith`) — independent of T002
- **US3 (P3)**: Depends on T001 and T002

T001 and T002 can run in parallel (different files, independent imports).

---

## Parallel Opportunities

```text
# T001 and T002 modify separate files — no dependency between them:
Task T001: Create infrastructure/monitoring/langsmith_tracer.py
Task T002: Add @traceable to infrastructure/llm/openai_client.py

# After T001 — T003 and T004 modify separate CLI entry points:
Task T003: Update src/teacher_assistant/main.py
Task T004: Update src/teacher_assistant/main_stream.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 (Foundational) ‖ T002 (US1) in parallel
2. **STOP and VALIDATE**: run quickstart.md steps 1 and 4
3. Continue T003 ‖ T004 (US2, parallel) → T005 (US3) → T006 (Polish)

### Full Delivery Order

T001 / T002 (parallel) → T003 / T004 (parallel) → T005 → T006
