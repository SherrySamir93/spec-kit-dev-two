# Conversation API Contract

**Feature**: 003-conversation-engine
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

`ConversationService` is the application-layer component responsible for all
conversation state management. CLI entry points and use cases interact with it through
the methods below. No caller MUST depend on the internal `ConversationHistory` directly.

---

## Class: ConversationService

**Location**: `src/teacher_assistant/application/services/conversation_service.py`

**Constructor**:

```python
ConversationService(session_id: str, max_turns: int = 20) -> None
```

- Creates an empty `ConversationHistory` for the session.
- `session_id` MUST be set at construction and MUST NOT change.
- MUST NOT make any network calls.

---

### Method: add_turn

```python
def add_turn(self, role: Literal["system", "user", "assistant"], content: str) -> None
```

**Contract**:
- Appends a new `ConversationTurn` with `role`, `content`, and the current UTC
  timestamp.
- Immediately calls `trim_history()` after appending.
- `role` MUST be one of `"system"`, `"user"`, `"assistant"`.

---

### Method: get_messages

```python
def get_messages(self) -> list[dict]
```

**Contract**:
- Returns all stored turns as a list of OpenAI-compatible message dicts:
  `[{"role": turn.role, "content": turn.content}, ...]`
- The system turn MUST appear first in the returned list (it is always stored at
  index 0 by the add/trim invariant).
- Returns an empty list when no turns have been added.
- MUST NOT modify internal state.

---

### Method: trim_history

```python
def trim_history(self) -> None
```

**Contract**:
- Called automatically after every `add_turn()` — callers SHOULD NOT call it directly.
- When `len(turns) > max_turns`: separates system turns from non-system turns,
  keeps all system turns, retains only the most recent non-system turns to fill
  remaining capacity, and reassembles the list.
- When `len(turns) <= max_turns`: no-op.
- The system turn MUST NEVER be removed by trimming.

---

### Method: clear

```python
def clear(self) -> None
```

**Contract**:
- Resets `history.turns` to an empty list.
- `session_id` and `max_turns` are preserved.
- After `clear()`, `get_messages()` returns `[]`.

---

## Class: PromptTemplate

**Location**: `src/teacher_assistant/domain/prompts.py`

**Constructor**:

```python
PromptTemplate(template: str) -> None
```

---

### Method: render

```python
def render(self, **kwargs: str) -> str
```

**Contract**:
- Replaces every `{placeholder}` in the template string with the corresponding
  `kwargs` value.
- Returns the fully substituted string.
- Raises `ValueError` when a required placeholder has no corresponding kwarg.
- Extra kwargs not referenced in the template are silently ignored.

---

## Updated: AnswerQuestionUseCase.execute

**Location**: `src/teacher_assistant/application/use_cases/answer_question.py`

```python
def execute(
    self,
    question: StudentQuestion,
    conversation_messages: list[dict] | None = None,
    conversation_service: ConversationService | None = None,
) -> TeacherAssistantResponse
```

**Contract**:
- When `conversation_service` is provided:
  - Calls `service.add_turn("user", question.content)` before the LLM call.
  - Uses `service.get_messages()` as the message list (ignores `conversation_messages`).
  - Calls `service.add_turn("assistant", answer)` after receiving the answer.
- When `conversation_service` is `None`: existing behaviour unchanged.
- MUST propagate `LLMCallError` without catching it.

---

## Breaking-Change Policy

Any change to a method signature, return type, or exception type in this contract
constitutes a breaking change and requires a constitution amendment with rationale
and migration plan.
