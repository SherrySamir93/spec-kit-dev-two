---

description: "Task list for Conversation Engine implementation"
---

# Tasks: Conversation Engine

**Input**: Design documents from `/specs/003-conversation-engine/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/conversation-api.md](contracts/conversation-api.md),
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

**Purpose**: Conversation domain models that US1 and US2 both depend on.

**⚠️ CRITICAL**: ConversationService (US1) and both CLI entry points (US1, US2) cannot
be implemented until T001 is complete.

- [x] T001 Extend `src/teacher_assistant/domain/models.py` with two new Pydantic
  `BaseModel` subclasses appended after the existing models:
  `ConversationTurn` (fields: `role: Literal["system", "user", "assistant"]`,
  `content: str`, `timestamp: datetime` defaulting to `datetime.utcnow()`);
  `ConversationHistory` (fields: `session_id: str`,
  `turns: list[ConversationTurn] = []`, `max_turns: int = 20`);
  add `from typing import Literal` to the existing imports

**Checkpoint**: `ConversationTurn` and `ConversationHistory` importable from
`teacher_assistant.domain.models` before any user story work begins.

---

## Phase 3: User Story 1 — Conversation Context Preserved (Priority: P1) 🎯 MVP

**Goal**: Multi-turn conversation state is maintained across Q&A cycles; the system
turn is never lost; history is bounded at `max_turns`.

**Independent Test**: Run quickstart.md steps 1–2 and 5 — construct ConversationService,
add turns, verify trim/get/clear behaviour, verify use case accepts the parameter.
All steps run offline.

### Implementation for User Story 1

- [x] T002 [US1] Create `src/teacher_assistant/application/services/conversation_service.py`
  with `ConversationService`:
  `__init__(self, session_id: str, max_turns: int = 20) -> None` creating an empty
  `ConversationHistory(session_id=session_id, max_turns=max_turns)` stored as
  `self._history`;
  `add_turn(self, role: Literal["system","user","assistant"], content: str) -> None`
  appending `ConversationTurn(role=role, content=content)` to `self._history.turns`
  then calling `self.trim_history()`;
  `get_messages(self) -> list[dict]` returning
  `[{"role": t.role, "content": t.content} for t in self._history.turns]`;
  `trim_history(self) -> None` — when `len(self._history.turns) > self._history.max_turns`:
  separate system turns from non-system turns, keep all system turns plus the most
  recent `(max_turns - len(system_turns))` non-system turns, reassemble;
  `clear(self) -> None` resetting `self._history.turns = []`
- [x] T003 [US1] Update `execute()` in
  `src/teacher_assistant/application/use_cases/answer_question.py`:
  add optional parameter `conversation_service: ConversationService | None = None`
  after `conversation_messages`; when `conversation_service` is not `None`: call
  `conversation_service.add_turn("user", question.content)`, use
  `conversation_service.get_messages()` as the message list (ignoring
  `conversation_messages`), call `self._client.complete(messages)`, then call
  `conversation_service.add_turn("assistant", answer)` before building the response;
  when `None`: existing `conversation_messages` path unchanged;
  add `from teacher_assistant.application.services.conversation_service import
  ConversationService` import (guarded with `TYPE_CHECKING` or direct)
- [x] T004 [US1] Create `src/teacher_assistant/main.py`:
  import `Settings`, `OpenAIClient`, `AnswerQuestionUseCase`, `ConversationService`,
  `StudentQuestion`, `SYSTEM_PROMPT`, `Console`, `Panel`, `Prompt`;
  `main() -> None` — generate `session_id = str(uuid4())`, create `Settings`,
  `OpenAIClient(settings)`, `AnswerQuestionUseCase(client)`,
  `ConversationService(session_id)`, add system turn via
  `svc.add_turn("system", SYSTEM_PROMPT)`; print welcome in
  `rich.Panel("Teacher Assistant", ...)`; loop: `user_input = Prompt.ask("[You]")`,
  skip if empty, break on `"exit"` with goodbye Panel, create
  `StudentQuestion(content=user_input)`, call `use_case.execute(q, conversation_service=svc)`,
  display `response.answer` in `rich.Panel`; wrap `main()` in
  `if __name__ == "__main__"` guard

**Checkpoint**: User Story 1 independently verifiable — run quickstart.md steps 1–2
and 5. Run `python src/teacher_assistant/main.py` for live end-to-end (step 6 — needs API key).

---

## Phase 4: User Story 2 — Streaming Chat Interface (Priority: P2)

**Goal**: Answer tokens appear incrementally in the terminal; conversation context
persists across turns in the same session.

**Independent Test**: Run `python src/teacher_assistant/main_stream.py`, type a
question and observe incremental output; type a follow-up and observe context carried
forward (step 7 — needs API key).

### Implementation for User Story 2

- [x] T005 [US2] Create `src/teacher_assistant/main_stream.py`:
  import `Settings`, `OpenAIClient`, `ConversationService`, `SYSTEM_PROMPT`, `Console`,
  `Panel`, `Prompt`, `uuid4`;
  `main() -> None` — generate `session_id`, create `Settings`, `OpenAIClient(settings)`,
  `ConversationService(session_id)`, add system turn; `console = Console()`;
  print welcome in `rich.Panel`; loop: `user_input = Prompt.ask("[You]")`,
  skip if empty, break on `"exit"` with goodbye Panel;
  `svc.add_turn("user", user_input)`,
  stream with `tokens: list[str] = []`, iterate
  `client.stream_complete(svc.get_messages())` yielding each token via
  `console.print(token, end="", highlight=False)`, append to `tokens`;
  `console.print()` after stream completes; assemble
  `full_response = "".join(tokens)`, call `svc.add_turn("assistant", full_response)`;
  wrap `main()` in `if __name__ == "__main__"` guard

**Checkpoint**: User Story 2 independently verifiable — run
`python src/teacher_assistant/main_stream.py` (step 7).

---

## Phase 5: User Story 3 — Reusable Prompt Templates (Priority: P3)

**Goal**: Prompt variants can be defined once and rendered with variable values;
missing required variables raise a clear error.

**Independent Test**: Run quickstart.md steps 3–4 — render templates with valid and
invalid kwargs. All steps run offline.

### Implementation for User Story 3

- [x] T006 [P] [US3] Extend `src/teacher_assistant/domain/prompts.py` with:
  `PromptTemplate` class — `__init__(self, template: str) -> None` storing
  `self._template = template`; `render(self, **kwargs: str) -> str` calling
  `str.format_map(kwargs)` on `self._template`, catching `KeyError as e` and
  re-raising `ValueError(f"Missing required template variable: {e}")`;
  three module-level instances after the existing constants:
  `SUBJECT_AWARE_PROMPT = PromptTemplate(...)` with `{subject}` placeholder,
  `GRADE_LEVEL_PROMPT = PromptTemplate(...)` with `{grade_level}` placeholder,
  `DETAILED_ANSWER_PROMPT = PromptTemplate(...)` with `{detail_level}` placeholder;
  each template string should be a complete instructional sentence incorporating
  its placeholder naturally

**Checkpoint**: User Story 3 independently verifiable — run quickstart.md steps 3–4
(no API key needed).

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T007 [P] Run all 7 steps in `specs/003-conversation-engine/quickstart.md` to
  validate the complete Conversation Engine feature; steps 1–5 run offline, steps 6–7
  require a live `OPENAI_API_KEY`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Foundational (Phase 2)**: T001 — no dependencies; start immediately
- **US1 (Phase 3)**: T002 and T003/T004 depend on T001 completing;
  T003 depends on T002 (imports `ConversationService`);
  T004 depends on T002 and T003 (uses both)
- **US2 (Phase 4)**: T005 depends on T002 only — independent of T003 and T004
- **US3 (Phase 5)**: T006 has NO dependencies — can run in parallel with any phase
  (it modifies `domain/prompts.py`, a separate file from all other tasks)
- **Polish (Phase 6)**: T007 depends on T002–T006 all complete

### User Story Dependencies

- **US1 (P1)**: Depends on Foundational (T001) — no dependency on US2 or US3
- **US2 (P2)**: Depends on T001 + T002 — independent of T003, T004, and T006
- **US3 (P3)**: Depends on nothing — fully independent; T006 can start immediately

---

## Parallel Opportunities

```text
# T006 (US3) can run alongside any other task — different file:
Task T001: Extend domain/models.py  ──┐
Task T006: Extend domain/prompts.py ──┘  (different files, zero shared state)

# After T002 completes — T003/T004 and T005 have no shared files:
Task T003: Update answer_question.py
Task T004: Create main.py
Task T005: Create main_stream.py      (all depend on T002; independent of each other)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 2: T001 (domain models)
2. Complete T002: ConversationService
3. Complete T003: update AnswerQuestionUseCase
4. Complete T004: non-streaming main.py
5. **STOP and VALIDATE**: run quickstart.md steps 1–2, 5, 6
6. Continue T005 (US2) → T006 (US3) → T007 (Polish)

### Full Delivery Order

T001 / T006 (parallel) → T002 → T003 / T004 / T005 (parallel) → T007
