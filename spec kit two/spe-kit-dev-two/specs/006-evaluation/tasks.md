---

description: "Task list for Evaluation Suite implementation"
---

# Tasks: Evaluation Suite

**Input**: Design documents from `/specs/006-evaluation/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/evaluation-api.md](contracts/evaluation-api.md),
[quickstart.md](quickstart.md)

**Tests**: No pytest test tasks — the evaluation scripts in `tests/evaluation/` ARE the
evaluation artifacts; they are run directly as Python scripts, not via pytest.

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: No new directory structure required — `infrastructure/evaluation/` and
`tests/evaluation/` already exist from the scaffold cluster. Proceed directly to
Foundational.

---

## Phase 2: Foundational (Blocking Prerequisite)

**Purpose**: `EvaluationResult` domain model that US1, US2, and US3 all depend on.
US3 (structured inspectable results) is fully satisfied by this single task.

**⚠️ CRITICAL**: Both evaluation scripts and `DeepEvalRunner` require `EvaluationResult`
before implementation can begin.

- [x] T001 Extend `src/teacher_assistant/domain/models.py` with `EvaluationResult`
  as a new Pydantic `BaseModel` appended after the existing models:
  fields: `test_case_id: str`, `question: str`, `expected_answer: str`,
  `actual_answer: str`, `passed: bool`,
  `score: float | None = None`, `metric_name: str | None = None`,
  `evaluated_at: datetime = Field(default_factory=datetime.utcnow)`;
  no new imports needed — `datetime`, `Field`, and `BaseModel` already imported

**Checkpoint**: `EvaluationResult` importable, constructable with optional fields
absent (quickstart.md step 1 — offline). US3 is fully satisfied by this checkpoint.

---

## Phase 3: User Story 1 — Developer Runs a Quick Sanity Check (Priority: P1) 🎯 MVP

**Goal**: 10 questions across 5 subjects evaluated with a keyword heuristic, displayed
in a colour-coded rich table with a summary pass count.

**Independent Test**: Run quickstart.md step 3 — `python tests/evaluation/manual_eval.py`
produces a 10-row table and summary (requires live API).

### Implementation for User Story 1

- [x] T002 [US1] Create `tests/evaluation/manual_eval.py`:
  define `QA_PAIRS: list[dict]` with 10 entries `{"question": str, "expected_answer": str}`
  covering 2 questions each for mathematics, science, history, literature, geography;
  `main()` — load `Settings`, create `OpenAIClient(settings)` and
  `AnswerQuestionUseCase(client)`;
  for each pair with index `i`: create `StudentQuestion(content=pair["question"])`,
  call `use_case.execute(q)`, compute
  `passed = len(set(pair["expected_answer"].lower().split()) &
  set(response.answer.lower().split())) >= 2`,
  build `EvaluationResult(test_case_id=f"tc-{i+1:03d}", question=..., expected_answer=...,
  actual_answer=response.answer, passed=passed)`;
  build `rich.Table` with title `"Manual Evaluation Results"` and columns
  `"ID"`, `"Question"` (40 chars), `"Expected"` (30 chars), `"Actual"` (30 chars),
  `"Passed"`;
  add each row with `style="green"` when `passed` else `style="red"`;
  print table then `console.print(f"{sum(r.passed for r in results)}/10 test cases passed")`;
  wrap in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 1 independently verifiable — run `python tests/evaluation/manual_eval.py`
(quickstart.md step 3).

---

## Phase 4: User Story 2 — Developer Measures Answer Quality With a Formal Metric (Priority: P2)

**Goal**: Automated relevancy-metric scoring of 10 QA pairs, results persisted to
`results.json` with timestamp, summary printed to console.

**Independent Test**: Run quickstart.md steps 2, 4–5 — `DeepEvalRunner` constructs
offline (step 2); suite produces `results.json` with correct structure (step 4);
second run overwrites the file with a later timestamp (step 5).

### Implementation for User Story 2

- [x] T003 [US2] Create `src/teacher_assistant/infrastructure/evaluation/deepeval_runner.py`
  with `DeepEvalRunner`:
  imports: `from deepeval.test_case import LLMTestCase`,
  `from deepeval.metrics import AnswerRelevancyMetric`;
  `__init__(self, client: OpenAIClient) -> None` — stores client, creates
  `self._use_case = AnswerQuestionUseCase(client)`;
  `build_test_cases(self, qa_pairs: list[dict]) -> list[LLMTestCase]` — for each pair
  creates `StudentQuestion`, calls `self._use_case.execute(q)`, returns
  `LLMTestCase(input=pair["question"], actual_output=response.answer,
  expected_output=pair["expected_answer"])`;
  `run_suite(self, test_cases: list[LLMTestCase]) -> list[EvaluationResult]` — creates
  `AnswerRelevancyMetric(threshold=0.7)`, for each case calls
  `metric.measure(test_case)`, reads `metric.score` and success flag, builds
  `EvaluationResult(test_case_id=f"tc-{i+1:03d}", ..., passed=metric.is_successful(),
  score=metric.score, metric_name="AnswerRelevancy")`;
  wrap `metric.measure()` in try/except and re-raise as `EvaluationError`
- [x] T004 [US2] Create `tests/evaluation/deepeval_suite.py`:
  import `DeepEvalRunner`, `Settings`, `OpenAIClient`, `Console`, `json`, `datetime`,
  `Path`;
  define the same `QA_PAIRS` list as `manual_eval.py` (identical 10 entries);
  `run_evaluation() -> None` — create runner, call `build_test_cases(QA_PAIRS)` then
  `run_suite(test_cases)`;
  build results dict:
  `{"run_at": datetime.utcnow().isoformat(), "total": 10, "passed": sum(r.passed),
  "pass_rate": sum(r.passed)/10, "results": [r.model_dump(mode="json") for r in results]}`;
  write to `tests/evaluation/results.json` (overwrite);
  print with `Console`: average score and count above threshold;
  wrap in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 2 independently verifiable — run quickstart.md steps 2, 4–5.

---

## Phase 5: User Story 3 — Evaluation Results Are Structured and Inspectable (Priority: P3)

**Goal**: `EvaluationResult` instances are fully typed, field-accessible, and
constructable with optional fields absent.

US3 is **fully satisfied by T001** (Foundational). No additional implementation is
required. Verify via quickstart.md step 1 (offline).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T005 [P] Run quickstart.md steps 1–2 (offline) to validate `EvaluationResult`
  construction and `DeepEvalRunner` import without network calls; confirm optional
  fields default to `None`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 — no dependencies; start immediately
- **US1 (Phase 3)**: T002 depends on T001 — independent of T003/T004
- **US2 (Phase 4)**: T003 depends on T001; T004 depends on T003
- **Polish (Phase 6)**: T005 depends on T001 and T003

### User Story Dependencies

- **US1 (P1)**: Depends only on T001 — independent of US2
- **US2 (P2)**: T003 depends on T001; T004 depends on T003
- **US3 (P3)**: Fully satisfied by T001

T002 and T003 can run in parallel after T001 completes (different files).

---

## Parallel Opportunities

```text
# After T001 — T002 and T003 modify separate files:
Task T002: Create tests/evaluation/manual_eval.py          (US1)
Task T003: Create infrastructure/evaluation/deepeval_runner.py  (US2)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 (Foundational — EvaluationResult)
2. Complete T002 (manual_eval.py)
3. **STOP and VALIDATE**: run quickstart.md steps 1 and 3
4. Continue T003 → T004 (US2) → T005 (Polish)

### Full Delivery Order

T001 → T002 / T003 (parallel) → T004 → T005
