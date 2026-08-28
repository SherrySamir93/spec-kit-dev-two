---

description: "Task list for project scaffold implementation"
---

# Tasks: Project Scaffold

**Input**: Design documents from `/specs/001-project-scaffold/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/package-api.md](contracts/package-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — the feature specification does not request TDD; quickstart
validation steps serve as acceptance verification.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the physical directory skeleton and empty package markers that every
user story depends on. No runtime logic — structure only.

- [x] T001 Create `src/teacher_assistant/` package tree: add empty `__init__.py` files
  for `src/teacher_assistant/`, `src/teacher_assistant/domain/`,
  `src/teacher_assistant/application/`, `src/teacher_assistant/application/use_cases/`,
  `src/teacher_assistant/application/services/`,
  `src/teacher_assistant/infrastructure/`,
  `src/teacher_assistant/infrastructure/config/`,
  `src/teacher_assistant/infrastructure/llm/`,
  `src/teacher_assistant/infrastructure/monitoring/`,
  `src/teacher_assistant/infrastructure/evaluation/`
- [x] T002 [P] Create `tests/` package tree: add `tests/__init__.py` and empty
  `tests/evaluation/` directory
- [x] T003 [P] Create `experiments/` directory (empty, reserved for future use)

---

## Phase 2: Foundational (Blocking Prerequisite)

**Purpose**: Create `pyproject.toml` — the single artifact that makes `pip install -e .`
possible. Every user story is blocked until this phase is complete.

**⚠️ CRITICAL**: No user story work can be verified until `pip install -e .` succeeds.

- [x] T004 Create `pyproject.toml` at project root with:
  hatchling build backend (`[build-system]`); project name
  `teacher-assistant-phase-1`; `requires-python = ">=3.11"`;
  runtime dependencies: `openai>=1.40.0`, `pydantic>=2.0.0`,
  `pydantic-settings>=2.0.0`, `langsmith>=0.1.0`, `deepeval>=1.0.0`,
  `rich>=13.0.0`, `python-dotenv>=1.0.0`;
  `[tool.hatch.build.targets.wheel] packages = ["src/teacher_assistant"]`

**Checkpoint**: Run `pip install -e .` — must exit 0 before proceeding to user stories.

---

## Phase 3: User Story 1 — Install Project Successfully (Priority: P1) 🎯 MVP

**Goal**: Developer can install the project and import any package in the
`teacher_assistant` namespace without error.

**Independent Test**: In a clean virtual environment:
`pip install -e .` exits 0 → `python -c "import teacher_assistant; print('ok')"` prints `ok`
→ all sub-namespace imports resolve (quickstart.md steps 1–3).

### Implementation for User Story 1

- [x] T005 [US1] Create `data/faq.json` at project root `data/` directory with content
  `[]` (empty JSON array) as the FAQ data placeholder

**Checkpoint**: User Story 1 is now independently verifiable. Run quickstart.md steps 1–3
to confirm the package installs and all namespaces are importable.

---

## Phase 4: User Story 2 — Configure System Without Touching Source Code (Priority: P2)

**Goal**: Developer can control all system behaviour (API credentials, model, logging)
by editing a local environment file — zero source-file changes required.

**Independent Test**: With `OPENAI_API_KEY=test-key` set:
`Settings()` resolves with correct values; omitting optional fields uses documented
defaults; omitting `OPENAI_API_KEY` raises a validation error (quickstart.md steps 5–7).

### Implementation for User Story 2

- [x] T006 [P] [US2] Implement `Settings` class in
  `src/teacher_assistant/infrastructure/config/settings.py`:
  inherit `BaseSettings`; declare typed fields `openai_api_key: str`,
  `openai_model: str = "gpt-4o"`, `openai_temperature: float = 0.7`,
  `openai_max_tokens: int = 1000`, `langsmith_api_key: str | None = None`,
  `langsmith_project: str = "teacher-assistant-phase-1"`,
  `log_level: str = "INFO"`; set
  `model_config = SettingsConfigDict(env_file=".env", extra="ignore")`
- [x] T007 [P] [US2] Create `.env.example` at project root listing all 7 environment
  variables (`OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_TEMPERATURE`,
  `OPENAI_MAX_TOKENS`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LOG_LEVEL`)
  each with a placeholder value and an inline comment explaining its purpose

**Checkpoint**: User Story 2 is independently verifiable. Run quickstart.md steps 5–7
to confirm Settings loads, defaults apply, and missing required key raises.

---

## Phase 5: User Story 3 — Handle Failures with Meaningful Error Types (Priority: P3)

**Goal**: Developer can catch exactly the right exception type for each failure domain
(LLM, config, data, evaluation) without parsing message strings.

**Independent Test**: Each of the four exception classes is importable, constructable
with a string message, and independently catchable — verified with no network access
(quickstart.md step 4).

### Implementation for User Story 3

- [x] T008 [US3] Implement exception hierarchy in
  `src/teacher_assistant/domain/exceptions.py`:
  define `LLMCallError(Exception)`, `ConfigurationError(Exception)`,
  `FAQLoadError(Exception)`, `EvaluationError(Exception)` — each accepts
  `message: str`, calls `super().__init__(message)`, zero imports in file

**Checkpoint**: User Story 3 is independently verifiable. Run quickstart.md step 4 to
confirm all four exception types behave as contracted.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Environment hygiene and full-scaffold acceptance validation.

- [x] T009 [P] Create or update `.gitignore` at project root: ensure `.env` is listed
  to prevent accidental credential commits; also ignore common Python artefacts
  (`__pycache__/`, `*.pyc`, `.pytest_cache/`, `dist/`, `*.egg-info/`)
- [x] T010 Run all 8 steps in `specs/001-project-scaffold/quickstart.md` to validate
  the complete scaffold end-to-end; confirm each step prints its expected success message

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately; T002 and T003 can run in
  parallel with T001
- **Foundational (Phase 2)**: Depends on Setup (Phase 1) completion — **blocks all
  user stories**
- **User Story phases (3–5)**: All depend on Foundational completion; may proceed in
  priority order (P1 → P2 → P3) or in parallel if capacity allows — each story is
  independently verifiable after its checkpoint
- **Polish (Phase 6)**: Depends on all user story phases; T009 and T010 can run in
  parallel once stories are complete

### User Story Dependencies

- **US1 (P1)**: Depends only on Phase 1 + Phase 2 — no dependency on US2 or US3
- **US2 (P2)**: Depends only on Phase 1 + Phase 2 — no dependency on US1 or US3
- **US3 (P3)**: Depends only on Phase 1 + Phase 2 — no dependency on US1 or US2

All three user stories can run concurrently after Phase 2 completes.

### Within Each User Story

- Core file created before checkpoint validation
- Quickstart verification performed at checkpoint before moving to next story

---

## Parallel Opportunities

```text
# Phase 1 — run T002 and T003 in parallel with T001:
Task T001: Create src/teacher_assistant/ __init__.py tree
Task T002: Create tests/__init__.py + tests/evaluation/
Task T003: Create experiments/

# Phase 4 — T006 and T007 have no shared files:
Task T006: Implement Settings class in infrastructure/config/settings.py
Task T007: Create .env.example at project root

# Phase 6 — T009 can run while T010 is being prepared:
Task T009: Create/update .gitignore
Task T010: Run quickstart.md validation
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001–T003)
2. Complete Phase 2: Foundational (T004) — run `pip install -e .`
3. Complete Phase 3: US1 (T005)
4. **STOP and VALIDATE**: Run quickstart.md steps 1–3; confirm install and namespace imports
5. Continue to Phase 4 (US2) then Phase 5 (US3)
6. Complete Phase 6: Polish (T009–T010)

### Full Delivery Order

T001 → T002/T003 (parallel) → T004 → T005 → T006/T007 (parallel) → T008 → T009/T010 (parallel)
