# Data Model: LLM Core

**Feature**: 002-llm-core
**Date**: 2026-08-28

---

## Entity: StudentQuestion

Represents a question submitted by a student to the teacher assistant.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `question_id` | `str` | `str(uuid4())` | auto | Unique identifier for the question |
| `content` | `str` | — | yes | The full text of the student's question |
| `subject` | `str \| None` | `None` | no | Optional academic subject area (e.g., "mathematics") |
| `created_at` | `datetime` | `utcnow()` | auto | UTC timestamp of question creation |

**Invariants**:
- `question_id` MUST be unique and non-empty.
- `content` MUST be a non-empty string.
- `created_at` is set at construction time and MUST NOT be mutated.

---

## Entity: TeacherAssistantResponse

Represents the teacher assistant's answer to a `StudentQuestion`.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `response_id` | `str` | `str(uuid4())` | auto | Unique identifier for this response |
| `question_id` | `str` | — | yes | Foreign key linking to the originating `StudentQuestion` |
| `answer` | `str` | — | yes | The full answer text returned by the assistant |
| `confidence` | `float` | — | yes | Confidence score in range [0.0, 1.0]; fixed at 0.8 in Phase 1 |
| `sources_used` | `list[str]` | `[]` | no | Citations or source references; empty in Phase 1 |
| `model_used` | `str` | — | yes | Identifier of the LLM model that produced the answer |
| `tokens_used` | `int` | — | yes | Total token count for the completion call |
| `created_at` | `datetime` | `utcnow()` | auto | UTC timestamp of response creation |

**Invariants**:
- `response_id` MUST be unique and non-empty.
- `question_id` MUST match a `StudentQuestion.question_id`.
- `confidence` MUST be in [0.0, 1.0].
- `answer` MUST be non-empty on a successful completion.
- `tokens_used` MUST be a non-negative integer.

---

## Constant: SYSTEM_PROMPT

A fixed string stored in `domain/prompts.py` that is prepended to every conversation
sent to the assistant.

| Attribute | Value |
|---|---|
| Name | `SYSTEM_PROMPT` |
| Role | `"system"` message injected at position 0 of every message list |
| Content | Educational framing that instructs the assistant to provide clear, accurate, level-appropriate, and encouraging answers |

---

## Constant: CLASSIFICATION_PROMPT

A fixed string stored in `domain/prompts.py` describing four question categories for
future classification use.

| Category | Meaning |
|---|---|
| factual | Questions with a single correct answer based on established facts |
| conceptual | Questions requiring explanation of ideas or principles |
| procedural | Questions asking how to perform a task or process |
| opinion | Questions asking for perspective or evaluation |

**Note**: This constant is defined as supporting infrastructure for a future cluster.
No classification use case is executed in this feature.

---

## Relationship Diagram

```
StudentQuestion ──────────────────────────────> TeacherAssistantResponse
  question_id (PK)          question_id (FK) ─┘
  content
  subject
  created_at                response_id (PK)
                            answer
                            confidence
                            sources_used
                            model_used
                            tokens_used
                            created_at
```

One `StudentQuestion` maps to one `TeacherAssistantResponse` per execution of
`AnswerQuestionUseCase`. Multiple responses to the same question are possible across
separate executions (each gets a distinct `response_id`).
