# Data Model: Conversation Engine

**Feature**: 003-conversation-engine
**Date**: 2026-08-28

---

## Entity: ConversationTurn

A single utterance within a conversation session.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `role` | `Literal["system","user","assistant"]` | — | yes | Speaker role; must be one of the three valid OpenAI message roles |
| `content` | `str` | — | yes | Full text of the utterance |
| `timestamp` | `datetime` | `utcnow()` | auto | UTC time when the turn was created |

**Invariants**:
- `role` MUST be exactly one of `"system"`, `"user"`, `"assistant"`.
- `content` MUST be non-empty.
- `timestamp` is set at construction and MUST NOT be mutated.

---

## Entity: ConversationHistory

The full ordered dialogue for one session.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `session_id` | `str` | — | yes | Unique identifier for the session |
| `turns` | `list[ConversationTurn]` | `[]` | auto | Ordered sequence of turns, earliest first |
| `max_turns` | `int` | `20` | no | Maximum number of turns before oldest non-system turns are dropped |

**Invariants**:
- `len(turns)` MUST never exceed `max_turns` after any `add_turn` + `trim` cycle.
- The system turn, when present, MUST always appear at index 0 in `turns`.
- `session_id` MUST be set at creation and MUST NOT change during the session.

---

## Entity: PromptTemplate

A reusable prompt string with named `{placeholder}` slots.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `template` | `str` | — | yes | The prompt string containing `{placeholder}` tokens |

**Behaviour**:
- `render(**kwargs) -> str`: Substitutes all `{placeholder}` tokens with the
  corresponding `kwargs` values and returns the resulting string.
- Missing required placeholder → raises `ValueError` with the missing key name.
- Extra `kwargs` beyond what the template references are silently ignored.

---

## Pre-defined Templates

Three `PromptTemplate` instances declared as module-level constants in `domain/prompts.py`:

| Name | Required Placeholder | Purpose |
|---|---|---|
| `SUBJECT_AWARE_PROMPT` | `{subject}` | Instructs the assistant to tailor its answer to a specific academic subject |
| `GRADE_LEVEL_PROMPT` | `{grade_level}` | Instructs the assistant to pitch its answer at a specific grade level |
| `DETAILED_ANSWER_PROMPT` | `{detail_level}` | Instructs the assistant to vary the depth of its explanation |

---

## Relationship Diagram

```
ConversationHistory
  session_id
  max_turns
  turns: list[ConversationTurn]  ──────────> ConversationTurn
                                               role
                                               content
                                               timestamp

ConversationService (application layer)
  ├── holds: ConversationHistory
  ├── add_turn()  ──► appends ConversationTurn, triggers trim
  ├── get_messages()  ──► returns list[dict] for LLM API
  └── clear()  ──► resets history.turns

AnswerQuestionUseCase (application layer)
  └── optionally updates ConversationService
      ├── add_turn("user", question.content)
      └── add_turn("assistant", answer)
```

---

## ConversationService State Machine

```
[INIT]  session created, turns = []
  │
  ▼ add_turn("system", SYSTEM_PROMPT)
[SYSTEM SET]  turns = [system_turn]
  │
  ▼ add_turn("user", ...) → trim → add_turn("assistant", ...)
[ACTIVE]  turns = [system, user_1, assistant_1, ..., user_n, assistant_n]
  │
  ▼ clear()
[CLEARED]  turns = []   (session_id preserved)
```
