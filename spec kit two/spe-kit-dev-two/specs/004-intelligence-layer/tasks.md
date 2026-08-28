---

description: "Task list for Intelligence Layer implementation"
---

# Tasks: Intelligence Layer

**Input**: Design documents from `/specs/004-intelligence-layer/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/intelligence-api.md](contracts/intelligence-api.md),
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

**Purpose**: No new directory structure required — all directories exist from previous
clusters. Proceed directly to Foundational.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: New domain models and the `OpenAIClient` usage-tracking fix that US1 and
US2 both depend on. T001 and T002 touch separate files and can run in parallel.

**⚠️ CRITICAL**: `ClassifyQuestionUseCase` (US1) and the dynamic confidence upgrade
(US2) both require these foundations before implementation can begin.

- [x] T001 Extend `src/teacher_assistant/domain/models.py` with two new Pydantic
  `BaseModel` subclasses appended after the existing models:
  `QuestionClassification` (fields: `label: Literal["factual","conceptual","procedural","opinion"]`,
  `confidence: float`, `reasoning: str`) and
  `ConfidenceRating` (fields: `score: float`, `reasoning: str`);
  `Literal` is already imported from cluster 003 — no new imports needed
- [x] T002 [P] Update `complete_structured()` in
  `src/teacher_assistant/infrastructure/llm/openai_client.py`:
  after `parsed = response.choices[0].message.parsed`, add
  `self._last_usage = response.usage` so that `last_token_count()` returns the correct
  token count after structured calls; this is a one-line addition before the `None`
  check

**Checkpoint**: `QuestionClassification` and `ConfidenceRating` importable; calling
`complete_structured()` followed by `last_token_count()` returns a non-zero count.

---

## Phase 3: User Story 1 — System Classifies a Student Question by Type (Priority: P1) 🎯 MVP

**Goal**: The system classifies a student question into exactly one of four categories
and returns a typed result with label, confidence, and reasoning.

**Independent Test**: Run quickstart.md steps 1–3 — verify models importable, invalid
label rejected, classification returns valid result (step 3 requires live API).

### Implementation for User Story 1

- [x] T003 [US1] Create `src/teacher_assistant/application/use_cases/classify_question.py`
  with `ClassifyQuestionUseCase`:
  `__init__(self, client: OpenAIClient) -> None` storing `self._client = client`;
  `execute(self, question: StudentQuestion) -> QuestionClassification` building
  `messages = [{"role": "system", "content": CLASSIFICATION_PROMPT},
  {"role": "user", "content": question.content}]` then calling
  `self._client.complete_structured(messages, QuestionClassification)` and
  returning the result; import `CLASSIFICATION_PROMPT` from `domain.prompts`

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md steps 1–3.

---

## Phase 4: User Story 2 — Answer Confidence Is Scored Dynamically (Priority: P2)

**Goal**: The Q&A response carries a dynamically assessed confidence value and a
combined token count covering both the answer and the scoring calls.

**Independent Test**: Run quickstart.md steps 4–5 — confidence in [0.0, 1.0],
`tokens_used` > 0 and covers both calls (both require live API).

### Implementation for User Story 2

- [x] T004 [US2] Update `execute()` in
  `src/teacher_assistant/application/use_cases/answer_question.py`:
  after `answer = self._client.complete(messages)`, store
  `tokens_answer = self._client.last_token_count()`;
  build confidence messages as
  `[{"role": "user", "content": f"Given this question: {question.content}\nAnd this answer: {answer}\nRate your confidence in the accuracy of the answer on a scale of 0.0 to 1.0"}]`;
  call `rating = self._client.complete_structured(confidence_messages, ConfidenceRating)`;
  store `tokens_confidence = self._client.last_token_count()`;
  replace `confidence=0.8` with `confidence=rating.score` and
  `tokens_used=self._client.last_token_count()` with
  `tokens_used=tokens_answer + tokens_confidence`;
  add `ConfidenceRating` to the imports from `teacher_assistant.domain.models`

**Checkpoint**: User Story 2 independently verifiable — run quickstart.md steps 4–5.

---

## Phase 5: User Story 3 — Developer Inspects Classification Results (Priority: P3)

**Goal**: A developer can run a standalone script that classifies five sample questions
and displays the results in a formatted table with label, confidence, and reasoning.

**Independent Test**: Run quickstart.md step 6 — `python experiments/classifier_test.py`
prints a table with at least two distinct labels (requires live API).

### Implementation for User Story 3

- [x] T005 [US3] Create `experiments/classifier_test.py`:
  import `Settings`, `OpenAIClient`, `ClassifyQuestionUseCase`, `StudentQuestion`,
  `Console`, `Table`;
  `main() -> None` — create client and `ClassifyQuestionUseCase(client)`; define
  `sample_questions: list[str]` with 5 entries spanning different subjects and types
  (e.g., a factual science question, a conceptual maths question, a procedural
  computing question, an opinion/recommendation question, a conceptual history
  question); build `rich.Table` with title `"Question Classifier Results"` and columns
  `"Question"` (first 50 chars), `"Label"`, `"Confidence"`, `"Reasoning Preview"`
  (first 80 chars); for each question call `use_case.execute(StudentQuestion(content=q))`
  and add a row; `console.print(table)`;
  wrap in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 3 independently verifiable — run
`python experiments/classifier_test.py` (step 6).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T006 [P] Run all 6 steps in `specs/004-intelligence-layer/quickstart.md` to
  validate the complete Intelligence Layer feature; steps 1–2 run offline,
  steps 3–6 require a live `OPENAI_API_KEY`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 ‖ T002 — different files, no dependencies;
  start immediately
- **US1 (Phase 3)**: T003 depends on T001 (`QuestionClassification`) and benefits
  from T002 (structured call token tracking)
- **US2 (Phase 4)**: T004 depends on T001 (`ConfidenceRating`) and T002 (token
  accumulation requires `complete_structured()` to update `_last_usage`)
- **US3 (Phase 5)**: T005 depends on T003 (`ClassifyQuestionUseCase`) — independent
  of T004
- **Polish (Phase 6)**: T006 depends on T003, T004, T005 all complete

### User Story Dependencies

- **US1 (P1)**: Depends on T001 + T002 — independent of US2 and US3
- **US2 (P2)**: Depends on T001 + T002 — independent of US1 and US3
- **US3 (P3)**: Depends on T003 (US1) — independent of US2

### Within Each User Story

- T003 and T004 can run in parallel after T001 + T002 complete (different files)

---

## Parallel Opportunities

```text
# Phase 2 — T001 and T002 modify separate files:
Task T001: Extend domain/models.py
Task T002: Fix openai_client.py complete_structured()

# After T001 + T002 — T003 and T004 have no shared files:
Task T003: Create classify_question.py   (US1)
Task T004: Update answer_question.py     (US2)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 + T002 in parallel (Foundational)
2. Complete T003 (ClassifyQuestionUseCase)
3. **STOP and VALIDATE**: run quickstart.md steps 1–3
4. Continue T004 (US2) → T005 (US3) → T006 (Polish)

### Full Delivery Order

T001 / T002 (parallel) → T003 / T004 (parallel) → T005 → T006
