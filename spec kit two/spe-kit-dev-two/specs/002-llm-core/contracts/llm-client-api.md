# LLM Client API Contract

**Feature**: 002-llm-core
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

`OpenAIClient` is the sole component permitted to import and invoke the OpenAI SDK.
All other layers communicate with the LLM exclusively through this class.
This document describes the public method contract that callers MUST depend on.

---

## Class: OpenAIClient

**Location**: `src/teacher_assistant/infrastructure/llm/openai_client.py`

**Constructor**:

```python
OpenAIClient(settings: Settings) -> None
```

- Accepts a fully-populated `Settings` instance.
- MUST NOT make any network calls at construction time.
- MUST NOT raise unless `settings` is `None` or of the wrong type.

---

### Method: complete

```python
def complete(
    self,
    messages: list[dict],
    temperature: float | None = None,
    max_tokens: int | None = None,
    top_p: float | None = None,
) -> str
```

**Contract**:
- Calls the LLM with the supplied message list.
- Uses `settings.openai_temperature`, `settings.openai_max_tokens` as defaults when
  the corresponding override parameter is `None`.
- Returns the full text of the first completion choice as a non-empty `str`.
- Updates internal token usage state after a successful call.
- MUST raise `LLMCallError` (never a raw `openai.APIError`) on any API failure.

---

### Method: stream_complete

```python
def stream_complete(
    self,
    messages: list[dict],
    temperature: float | None = None,
) -> Iterator[str]
```

**Contract**:
- Returns a lazy iterator that yields non-empty text fragments as they arrive.
- Empty delta chunks MUST be silently skipped — the caller never receives an empty
  string from the iterator.
- Does NOT update internal token usage state (streaming usage tracking is deferred).
- MUST raise `LLMCallError` on any API failure; the error MAY be raised on the first
  iteration rather than at call time.

---

### Method: complete_structured

```python
T = TypeVar("T", bound=BaseModel)

def complete_structured(
    self,
    messages: list[dict],
    response_model: type[T],
) -> T
```

**Contract**:
- `response_model` MUST be a `BaseModel` subclass; passing any other type is undefined
  behaviour.
- Returns a fully-populated instance of `response_model` with all fields accessible by
  name.
- MUST raise `LLMCallError` on any API failure, including parse failures.

---

### Method: last_token_count

```python
def last_token_count(self) -> int
```

**Contract**:
- Returns the `total_tokens` value from the most recent `complete()` call.
- Returns `0` before any `complete()` call has been made.
- Value is unchanged by `stream_complete()` or `complete_structured()` calls.

---

## Class: AnswerQuestionUseCase

**Location**: `src/teacher_assistant/application/use_cases/answer_question.py`

**Constructor**:

```python
AnswerQuestionUseCase(client: OpenAIClient) -> None
```

---

### Method: execute

```python
def execute(
    self,
    question: StudentQuestion,
    conversation_messages: list[dict] | None = None,
) -> TeacherAssistantResponse
```

**Contract**:
- Builds the message list: system prompt first, then `conversation_messages` (if any),
  then the user question as the final message.
- Calls `OpenAIClient.complete()` — MUST NOT call any OpenAI SDK method directly.
- Returns a `TeacherAssistantResponse` with:
  - `question_id` matching `question.question_id`
  - `answer` from the completion result
  - `confidence` fixed at `0.8`
  - `model_used` from `Settings.openai_model`
  - `tokens_used` from `OpenAIClient.last_token_count()`
  - `sources_used` as `[]`
- MUST propagate `LLMCallError` without catching it.

---

## Breaking-Change Policy

Any change to a method signature, return type, or exception type in this contract
constitutes a breaking change and requires a constitution amendment with rationale
and migration plan.
