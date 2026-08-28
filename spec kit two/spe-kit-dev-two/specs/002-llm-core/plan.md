# Implementation Plan: LLM Core

**Branch**: `002-llm-core` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-llm-core/spec.md`

## Summary

Implement the OpenAI infrastructure client (`OpenAIClient`) supporting standard
completion, streaming, and schema-validated structured outputs. Define the `StudentQuestion`
and `TeacherAssistantResponse` domain models and prompt constants. Wire the
`AnswerQuestionUseCase` that ties the domain to the client. Provide a standalone
parameter-comparison experiment script that sweeps temperature and max-token values and
renders results via a `rich` table. No new external dependencies are required — all
packages are already declared in `pyproject.toml`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: openai>=1.40.0 (beta.parse support), pydantic>=2.0.0,
rich>=13.0.0 — all already in pyproject.toml; no additions needed

**Storage**: N/A

**Testing**: No tests requested in this feature

**Target Platform**: Local development environment; requires live OpenAI API access
for the use case and experiment script

**Project Type**: Library (domain + use case) + standalone experiment script

**Performance Goals**: Standard completion returns a non-empty answer within 30 seconds
on a typical internet connection

**Constraints**:
- `openai` SDK MUST be imported only in `infrastructure/llm/openai_client.py`
- No prompt construction inside `OpenAIClient` — it accepts pre-built message lists
- No business logic inside `OpenAIClient` — routing decisions live in the use case
- `AnswerQuestionUseCase` MUST NOT import `openai` directly
- `domain/models.py` and `domain/prompts.py` MUST have zero infrastructure imports
- `TypeVar T` bound to `BaseModel` declared at module level in `openai_client.py`

**Scale/Scope**: Single-developer Phase 1; synchronous calls only; no retry logic;
streaming token usage tracking deferred

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `OpenAIClient` → infrastructure/llm/; domain models → domain/; use case → application/use_cases/; `Settings` injected via constructor |
| II. Language and Type Safety | ✅ PASS | `TypeVar`, `Iterator[str]`, full method signatures with return types; docstrings on all classes and public methods |
| III. Dependency & Config Management | ✅ PASS | No new dependencies; `Settings` injected — no hardcoded model names or API keys |
| IV. Code Quality and Isolation | ✅ PASS | `openai` imports restricted to `openai_client.py`; `APIError` caught and re-raised as `LLMCallError`; no I/O in domain layer |
| V. CLI and Observability | ✅ PASS | Experiment script uses `rich.table.Table`; LangSmith tracing wired in the monitoring cluster (out of scope here) |

No violations. Complexity Tracking section omitted.

## Project Structure

### Documentation (this feature)

```text
specs/002-llm-core/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── llm-client-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new files this feature)

```text
src/teacher_assistant/
├── domain/
│   ├── models.py                              (NEW)
│   └── prompts.py                             (NEW)
├── application/
│   └── use_cases/
│       └── answer_question.py                 (NEW)
└── infrastructure/
    └── llm/
        └── openai_client.py                   (NEW)

experiments/
└── parameter_comparison.py                    (NEW)
```

**Structure Decision**: Single-project layout; all new files slot into the existing
constitution-prescribed hierarchy. The `experiments/` directory already exists from
the scaffold cluster.
