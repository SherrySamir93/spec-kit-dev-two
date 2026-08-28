# Implementation Plan: Intelligence Layer

**Branch**: `004-intelligence-layer` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/004-intelligence-layer/spec.md`

## Summary

Add `QuestionClassification` and `ConfidenceRating` domain models. Implement
`ClassifyQuestionUseCase` which calls `complete_structured()` with the existing
`CLASSIFICATION_PROMPT`. Upgrade `AnswerQuestionUseCase.execute()` to replace the
hardcoded 0.8 confidence with a dynamic `ConfidenceRating` structured call, summing
both calls' token counts. Extend `complete_structured()` in `OpenAIClient` to update
`_last_usage` so that `last_token_count()` works correctly after structured calls.
Add a `classifier_test.py` experiment script. No new external dependencies.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: openai>=1.40.0 (beta.parse), pydantic>=2.0.0, rich>=13.0.0
— all already in `pyproject.toml`; no additions needed

**Storage**: N/A

**Testing**: No tests requested in this feature

**Target Platform**: Local development; live OpenAI API required for all use cases and
experiment scripts

**Project Type**: Library extension — new use case and domain models

**Performance Goals**: N/A — structured output calls behave like standard calls

**Constraints**:
- Classification MUST use `complete_structured()` — no free-text parsing
- `ConfidenceRating` call MUST remain internal to `AnswerQuestionUseCase`
- Confidence prompt MUST include both the question and the generated answer
- `complete_structured()` MUST be updated to track `_last_usage` so that
  `last_token_count()` returns valid counts after structured calls

**Scale/Scope**: Single-developer Phase 1; two sequential LLM calls per Q&A execution

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `QuestionClassification`/`ConfidenceRating` → domain/models.py; `ClassifyQuestionUseCase` → application/use_cases/; `complete_structured()` already in infrastructure/llm/ |
| II. Language and Type Safety | ✅ PASS | `Literal` type enforces valid category values; full type annotations on all new signatures |
| III. Dependency & Config Management | ✅ PASS | No new dependencies; no hardcoded values |
| IV. Code Quality and Isolation | ✅ PASS | `ConfidenceRating` internal to use case; OpenAI SDK never imported outside infrastructure |
| V. CLI and Observability | ✅ PASS | Experiment script uses `rich.Table`; no bare `print()` calls |

No violations. Complexity Tracking section omitted.

## Project Structure

### Documentation (this feature)

```text
specs/004-intelligence-layer/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── intelligence-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
src/teacher_assistant/
├── domain/
│   └── models.py                              (MODIFIED: + QuestionClassification, ConfidenceRating)
├── application/
│   └── use_cases/
│       ├── answer_question.py                 (MODIFIED: dynamic confidence scoring)
│       └── classify_question.py               (NEW)
└── infrastructure/
    └── llm/
        └── openai_client.py                   (MODIFIED: complete_structured tracks _last_usage)

experiments/
└── classifier_test.py                         (NEW)
```

**Structure Decision**: All changes slot into the existing layer hierarchy. The single
modification to `OpenAIClient` (updating `_last_usage` in `complete_structured`) is a
backward-compatible fix — callers that previously ignored the return of
`last_token_count()` after structured calls are unaffected.
