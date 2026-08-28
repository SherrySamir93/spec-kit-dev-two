# Intelligence API Contract

**Feature**: 004-intelligence-layer
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

This cluster adds `ClassifyQuestionUseCase` and upgrades `AnswerQuestionUseCase` with
dynamic confidence scoring. It also makes a backward-compatible fix to `OpenAIClient`
so that `last_token_count()` works correctly after `complete_structured()` calls.

---

## Class: ClassifyQuestionUseCase

**Location**: `src/teacher_assistant/application/use_cases/classify_question.py`

**Constructor**:

```python
ClassifyQuestionUseCase(client: OpenAIClient) -> None
```

---

### Method: execute

```python
def execute(self, question: StudentQuestion) -> QuestionClassification
```

**Contract**:
- Calls `client.complete_structured(messages, QuestionClassification)` using
  `CLASSIFICATION_PROMPT` as the system message and `question.content` as the
  user message.
- Returns a fully populated `QuestionClassification` instance.
- `label` MUST be one of `"factual"`, `"conceptual"`, `"procedural"`, `"opinion"`.
- MUST raise `LLMCallError` (never a raw SDK error) on any API or parse failure.
- MUST NOT call `complete()` or `stream_complete()`.

---

## Updated: AnswerQuestionUseCase.execute (confidence upgrade)

**Location**: `src/teacher_assistant/application/use_cases/answer_question.py`

The method signature is **unchanged**. The internal behaviour changes:

| Aspect | Before (cluster 002) | After (cluster 004) |
|---|---|---|
| `confidence` | Fixed `0.8` | `ConfidenceRating.score` from structured call |
| `tokens_used` | `last_token_count()` after `complete()` | Sum of both call counts |
| LLM calls per execution | 1 | 2 |

**Contract additions**:
- After generating `answer` via `complete()`, MUST make a second structured call for
  `ConfidenceRating` using a prompt that includes both `question.content` and `answer`.
- `tokens_used` in the response MUST equal the sum of token counts from both calls.
- The `ConfidenceRating` call MUST NOT be exposed as a public method or callable.
- MUST raise `LLMCallError` if either call fails; a partial response MUST NOT be
  returned if the confidence call fails.

---

## Updated: OpenAIClient.complete_structured (usage tracking fix)

**Location**: `src/teacher_assistant/infrastructure/llm/openai_client.py`

**Contract change** (backward-compatible):
- `complete_structured()` now updates `self._last_usage` after each successful call,
  consistent with `complete()`.
- `last_token_count()` returns the correct token count after a `complete_structured()`
  call.
- Existing callers that do not inspect `last_token_count()` after structured calls are
  unaffected.

---

## Breaking-Change Policy

Any change to a method signature, return type, or exception type in this contract
constitutes a breaking change and requires a constitution amendment with rationale
and migration plan.
