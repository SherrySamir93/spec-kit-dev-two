# FAQ Bot API Contract

**Feature**: 007-faq-bot
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

`FAQBotUseCase` is the primary new component. It composes `AnswerQuestionUseCase`
internally and exposes two public methods. The `main_faq.py` CLI is a composition
root — it has no importable public contract.

---

## Class: FAQBotUseCase

**Location**: `src/teacher_assistant/application/use_cases/faq_bot.py`

**Constructor**:

```python
FAQBotUseCase(client: OpenAIClient, faq_path: str = "data/faq.json") -> None
```

- Loads the FAQ list from `faq_path` at construction time.
- MUST raise `FAQLoadError` if the file does not exist or contains invalid JSON.
- MUST NOT make any network calls at construction time.
- Stores the loaded FAQ list in memory for the lifetime of the instance.

---

### Method: find_faq_match

```python
def find_faq_match(self, question: str) -> str | None
```

**Contract**:
- Tokenises `question` and each FAQ entry's `"question"` field: lowercase, strip
  ASCII punctuation, split on whitespace, collect into a set.
- Returns the FAQ entry's `"answer"` string when the token intersection has ≥ 3
  members.
- Returns `None` when no FAQ entry meets the threshold.
- Is **deterministic** — identical input always returns identical output.
- MUST NOT make any network calls.
- First matching FAQ entry wins; order is determined by position in `faq.json`.

---

### Method: execute

```python
def execute(self, question: StudentQuestion) -> TeacherAssistantResponse
```

**Contract**:
- Calls `find_faq_match(question.content)`.
- **When a match is found**: returns `TeacherAssistantResponse` with
  `answer` from FAQ, `confidence=1.0`, `tokens_used=0`,
  `sources_used=["faq_database"]`, `model_used="faq_local"`,
  `question_id=question.question_id`.
- **When no match**: delegates to `AnswerQuestionUseCase.execute(question)` and
  returns its response with `sources_used` set to `["llm"]`.
- MUST propagate `LLMCallError` from the fallback path without catching it.

---

## Breaking-Change Policy

Any change to `find_faq_match()` or `execute()` signatures, the three-word threshold,
or the sentinel values `"faq_database"` / `"faq_local"` / `"llm"` in `sources_used`
constitutes a breaking change requiring documentation.
