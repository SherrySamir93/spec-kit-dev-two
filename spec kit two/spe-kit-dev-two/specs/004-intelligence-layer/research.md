# Research: Intelligence Layer

**Feature**: 004-intelligence-layer
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: Reuse CLASSIFICATION_PROMPT for ClassifyQuestionUseCase

**Decision**: `ClassifyQuestionUseCase.execute()` uses the existing
`CLASSIFICATION_PROMPT` string constant from `domain/prompts.py` as the system
message. The user message is `question.content`. The call target is
`client.complete_structured(messages, QuestionClassification)`.

**Rationale**: `CLASSIFICATION_PROMPT` was defined in cluster 003 exactly for this
purpose — it describes the four categories. Reusing it avoids duplicating prompt
content and keeps all prompt strings in `domain/prompts.py` as the constitution
prescribes.

**Alternatives considered**:
- Inline the classification prompt inside the use case: scatters prompt content across
  the codebase; violates the single-source principle for prompts

---

## Decision 2: Token Count Accumulation for Two Sequential Calls

**Decision**: In `AnswerQuestionUseCase.execute()`, after the first `complete()` call,
store `tokens_answer = self._client.last_token_count()`. After the
`complete_structured()` confidence call, store
`tokens_confidence = self._client.last_token_count()`. Set
`tokens_used = tokens_answer + tokens_confidence`.

This requires `complete_structured()` to also update `self._last_usage` in
`OpenAIClient` — a backward-compatible change since no existing caller checks
`last_token_count()` immediately after a structured call.

**Rationale**: Storing the intermediate count before the second call is the simplest
approach that correctly sums both calls without changing the method return signature
of either call. Updating `complete_structured()` to track usage is a natural
completeness fix and makes the method consistent with `complete()`.

**Alternatives considered**:
- Return `(result, tokens)` tuple from `complete_structured()`: changes the contract
  documented in cluster 002; breaks existing callers
- Add a separate `last_structured_token_count()` method: unnecessary proliferation of
  token-counting methods

---

## Decision 3: Confidence Prompt Construction

**Decision**: Build the confidence rating messages as a local list inside
`AnswerQuestionUseCase.execute()` using an f-string for the user message:

```python
confidence_messages = [
    {
        "role": "user",
        "content": (
            f"Given this question: {question.content}\n"
            f"And this answer: {answer}\n"
            "Rate your confidence in the accuracy of the answer "
            "on a scale of 0.0 to 1.0"
        ),
    }
]
```

No system message is needed — the `ConfidenceRating` schema itself guides the
structured output format.

**Rationale**: The confidence prompt is specific to the use case and should not be
a module-level constant since it embeds runtime values (question and answer). An
f-string is simpler and more readable than a `PromptTemplate` for this purpose,
and since it is private to the use case, it does not need to be reusable.

**Alternatives considered**:
- `PromptTemplate` from `domain/prompts.py`: would require a new constant;
  overkill for a use-case-internal prompt
- Separate module-level string constant: leaks an internal implementation detail
  into the domain layer

---

## Decision 4: Literal Validation for QuestionClassification.label

**Decision**: Declare `label: Literal["factual", "conceptual", "procedural", "opinion"]`
on `QuestionClassification`. Pydantic validates this at construction time; the
`beta.parse()` structured output call enforces it at the schema level.

**Rationale**: When `beta.parse()` requests a `QuestionClassification` schema, the
OpenAI API generates JSON constrained to the declared `Literal` values. If the LLM
returns an unexpected value, the parse fails and raises a wrapped `LLMCallError`.
This satisfies SC-001 (100% of invalid labels cause failure) without any manual
validation code.

**Alternatives considered**:
- Runtime `if label not in VALID_LABELS` check: redundant with Pydantic validation
- `enum.Enum`: equivalent but more verbose; `Literal` is idiomatic for small fixed sets

---

## Decision 5: ConfidenceRating Scope

**Decision**: `ConfidenceRating` is defined in `domain/models.py` as a Pydantic
`BaseModel` (required for `complete_structured()`), but it is only imported and used
inside `answer_question.py`. It is not exported from any `__init__.py` and is not
mentioned in any contract document.

**Rationale**: The spec requires the confidence scoring mechanism to remain internal
to the use case. Placing the model in `domain/models.py` is necessary because
`complete_structured()` requires a `BaseModel` subclass, and domain models belong in
the domain layer. The encapsulation is enforced by convention (not re-exporting) rather
than by language-level access control.

**Alternatives considered**:
- Inner class inside `AnswerQuestionUseCase`: `BaseModel` subclasses work as inner
  classes but are less readable and harder to type-check
- Separate `domain/internal_models.py`: unnecessary module split for two models
