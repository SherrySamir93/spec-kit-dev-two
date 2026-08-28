---

description: "Task list for LLM Core implementation"
---

# Tasks: LLM Core

**Input**: Design documents from `/specs/002-llm-core/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/llm-client-api.md](contracts/llm-client-api.md),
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

**Purpose**: No new directory structure required — scaffold from cluster 001 is complete.
This phase is intentionally empty; proceed directly to Foundational.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Domain models and prompt constants that EVERY user story depends on.
Both tasks touch separate files and can run in parallel.

**⚠️ CRITICAL**: No user story implementation can begin until both T001 and T002 are
complete.

- [x] T001 Create `src/teacher_assistant/domain/models.py` with two Pydantic `BaseModel`
  subclasses: `StudentQuestion` (fields: `question_id: str` defaulting to
  `str(uuid4())`, `content: str`, `subject: str | None = None`,
  `created_at: datetime` defaulting to `datetime.utcnow()`) and
  `TeacherAssistantResponse` (fields: `response_id: str` defaulting to `str(uuid4())`,
  `question_id: str`, `answer: str`, `confidence: float`,
  `sources_used: list[str] = []`, `model_used: str`, `tokens_used: int`,
  `created_at: datetime` defaulting to `datetime.utcnow()`)
- [x] T002 [P] Create `src/teacher_assistant/domain/prompts.py` with two module-level
  string constants: `SYSTEM_PROMPT` (educational teacher assistant framing — clear,
  accurate, level-appropriate, encouraging) and `CLASSIFICATION_PROMPT` (describing the
  four question categories: factual, conceptual, procedural, opinion)

**Checkpoint**: `StudentQuestion`, `TeacherAssistantResponse`, `SYSTEM_PROMPT`, and
`CLASSIFICATION_PROMPT` are all importable before any user story work begins.

---

## Phase 3: User Story 1 — Student Receives an Answer (Priority: P1) 🎯 MVP

**Goal**: A student question submitted through the use case produces a non-empty,
educationally framed answer with populated metadata (confidence, model, token count).

**Independent Test**: Run quickstart.md steps 3–7 — constructs client, calls
`complete()`, runs use case end-to-end, verifies error wrapping.

### Implementation for User Story 1

- [x] T003 [US1] Create `src/teacher_assistant/infrastructure/llm/openai_client.py`:
  declare `T = TypeVar("T", bound=BaseModel)` at module level;
  implement `OpenAIClient.__init__(self, settings: Settings) -> None` initialising
  `self._client = openai.OpenAI(api_key=settings.openai_api_key)` and
  `self._settings = settings` and `self._last_usage = None`;
  implement `OpenAIClient.complete(self, messages, temperature, max_tokens, top_p) -> str`
  calling `chat.completions.create()` with settings defaults for `None` overrides,
  storing `response.usage` in `self._last_usage`, returning
  `response.choices[0].message.content`;
  implement `OpenAIClient.stream_complete(self, messages, temperature) -> Iterator[str]`
  as a generator yielding `chunk.choices[0].delta.content` when not `None`;
  implement `OpenAIClient.last_token_count(self) -> int` returning
  `self._last_usage.total_tokens` or `0`;
  all three call methods catching `openai.APIError` and re-raising as `LLMCallError`
- [x] T004 [US1] Create `src/teacher_assistant/application/use_cases/answer_question.py`:
  implement `AnswerQuestionUseCase.__init__(self, client: OpenAIClient) -> None` storing
  `self._client = client` and `self._settings = client._settings`;
  implement `execute(self, question: StudentQuestion,
  conversation_messages: list[dict] | None = None) -> TeacherAssistantResponse`
  building message list as `[{"role": "system", "content": SYSTEM_PROMPT}]` +
  `(conversation_messages or [])` + `[{"role": "user", "content": question.content}]`,
  calling `self._client.complete(messages)`, returning `TeacherAssistantResponse` with
  `question_id=question.question_id`, `answer=result`, `confidence=0.8`,
  `model_used=self._settings.openai_model`,
  `tokens_used=self._client.last_token_count()`, `sources_used=[]`

**Checkpoint**: User Story 1 fully verifiable — run quickstart.md steps 3–7.

---

## Phase 4: User Story 2 — Developer Compares Model Parameter Effects (Priority: P2)

**Goal**: A developer executes a single script and sees a formatted table comparing how
different temperature and max-token values affect response text.

**Independent Test**: Run quickstart.md step 8 — script executes and prints a complete
table with at least 6 rows.

### Implementation for User Story 2

- [x] T005 [US2] Create `experiments/parameter_comparison.py`: load `Settings` and
  create `OpenAIClient`; define a fixed test question about a school subject
  (e.g., "Explain what a food chain is."); sweep temperatures `[0.1, 0.7, 1.4]`
  calling `client.complete(messages, temperature=t, max_tokens=200)` for each;
  sweep max-token values `[50, 200, 500]` calling
  `client.complete(messages, max_tokens=n)` for each; build and print a
  `rich.Table` with title `"Parameter Comparison"` and columns `"Parameter"`,
  `"Value"`, `"Response Preview"` (first 100 chars of each result)

**Checkpoint**: User Story 2 independently verifiable — run
`python experiments/parameter_comparison.py` and confirm the table renders.

---

## Phase 5: User Story 3 — Application Receives a Schema-Validated Response (Priority: P3)

**Goal**: A calling component can request a structured response whose fields are
accessible by name with no string parsing required.

**Independent Test**: Import `complete_structured`, pass a simple Pydantic schema,
and verify direct field access on the returned object.

### Implementation for User Story 3

- [x] T006 [US3] Add `complete_structured(self, messages: list[dict],
  response_model: type[T]) -> T` to `OpenAIClient` in
  `src/teacher_assistant/infrastructure/llm/openai_client.py`:
  call `self._client.beta.chat.completions.parse(model=self._settings.openai_model,
  messages=messages, response_format=response_model)`;
  return `response.choices[0].message.parsed`;
  catch `openai.APIError` and re-raise as `LLMCallError`

**Checkpoint**: User Story 3 independently verifiable — import `OpenAIClient`, call
`complete_structured` with a known Pydantic schema, confirm fields are accessible by
name (quickstart.md step 3 covers client construction; a live call requires API access).

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Full-feature acceptance validation against the quickstart guide.

- [x] T007 [P] Run all 8 steps in `specs/002-llm-core/quickstart.md` to validate the
  complete LLM Core feature end-to-end; confirm each step prints its expected success
  message (steps 4–8 require a live `OPENAI_API_KEY`)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 and T002 can run in parallel — different files, no
  dependencies
- **US1 (Phase 3)**: T003 and T004 depend on Foundational completing; T004 depends on
  T003 (imports `OpenAIClient`)
- **US2 (Phase 4)**: T005 depends on T003 (imports `OpenAIClient`) — independent of
  T004
- **US3 (Phase 5)**: T006 extends T003's file — requires T003 to exist first
- **Polish (Phase 6)**: T007 depends on T003, T004, T005, T006 all complete

### User Story Dependencies

- **US1 (P1)**: Depends on Foundational (T001 + T002) — no dependency on US2 or US3
- **US2 (P2)**: Depends on T003 only — independent of US1's use case (T004) and US3
- **US3 (P3)**: Depends on T003 only — can start after T003, independent of T004/T005

### Within Each User Story

- Domain models before infrastructure before use case (T001/T002 → T003 → T004)
- `complete_structured` added to existing class after base class exists (T003 → T006)

---

## Parallel Opportunities

```text
# Phase 2 — T001 and T002 are in separate files:
Task T001: Create domain/models.py
Task T002: Create domain/prompts.py

# After T003 completes — T004 and T005 have no shared files:
Task T004: Create application/use_cases/answer_question.py
Task T005: Create experiments/parameter_comparison.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 2: Foundational (T001 + T002 in parallel)
2. Complete T003: OpenAIClient (complete, stream_complete, last_token_count)
3. Complete T004: AnswerQuestionUseCase
4. **STOP and VALIDATE**: Run quickstart.md steps 1–7
5. Continue with T005 (US2) → T006 (US3) → T007 (Polish)

### Full Delivery Order

T001/T002 (parallel) → T003 → T004/T005 (parallel) → T006 → T007
