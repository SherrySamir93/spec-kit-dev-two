# Data Model: Intelligence Layer

**Feature**: 004-intelligence-layer
**Date**: 2026-08-28

---

## Entity: QuestionClassification

The result of classifying a student question into one of four pedagogical categories.
Returned by `ClassifyQuestionUseCase.execute()`.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `label` | `Literal["factual","conceptual","procedural","opinion"]` | — | yes | The category the question belongs to; exactly one of the four valid values |
| `confidence` | `float` | — | yes | The LLM's certainty in the classification; range [0.0, 1.0] |
| `reasoning` | `str` | — | yes | A brief explanation of why the question was assigned this category |

**Invariants**:
- `label` MUST be one of the four valid category values; any other value causes the
  structured output call to fail.
- `confidence` MUST be in [0.0, 1.0].
- `reasoning` MUST be non-empty.

**Category definitions**:

| Label | Meaning |
|---|---|
| `factual` | Questions with a single correct answer based on established facts |
| `conceptual` | Questions requiring explanation of ideas or principles |
| `procedural` | Questions about how to perform a task or process step by step |
| `opinion` | Questions asking for a perspective or recommendation |

---

## Entity: ConfidenceRating

An internal structured assessment of answer quality. Used exclusively inside
`AnswerQuestionUseCase` to replace the hardcoded 0.8 placeholder. **Not part of the
public contract** — not re-exported or referenced outside the use case.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `score` | `float` | — | yes | Self-assessed confidence in the accuracy of the answer; range [0.0, 1.0] |
| `reasoning` | `str` | — | yes | Brief explanation of the confidence level |

**Invariants**:
- `score` MUST be in [0.0, 1.0].
- `reasoning` MUST be non-empty.

---

## Updated Entity: TeacherAssistantResponse (cluster 002 → cluster 004)

The `confidence` and `tokens_used` fields are now fully dynamic:

| Field | Previous (cluster 002) | Updated (cluster 004) |
|---|---|---|
| `confidence` | Hardcoded `0.8` | `ConfidenceRating.score` from structured self-assessment |
| `tokens_used` | Single `complete()` call count | Sum of answer call + confidence call token counts |

All other fields (`response_id`, `question_id`, `answer`, `sources_used`, `model_used`,
`created_at`) are unchanged.

---

## Relationship Diagram

```
StudentQuestion
  │
  ▼ ClassifyQuestionUseCase.execute()
QuestionClassification
  label, confidence, reasoning

StudentQuestion
  │
  ▼ AnswerQuestionUseCase.execute()
  ├─ complete()  ──────────────────────────────> answer: str
  │                                              tokens_answer: int
  │
  └─ complete_structured(ConfidenceRating)  ───> ConfidenceRating (internal)
                                                 score: float
                                                 tokens_confidence: int
  │
  ▼
TeacherAssistantResponse
  answer       ← from complete()
  confidence   ← from ConfidenceRating.score
  tokens_used  ← tokens_answer + tokens_confidence
```
