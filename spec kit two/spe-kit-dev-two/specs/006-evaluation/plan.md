# Implementation Plan: Evaluation Suite

**Branch**: `006-evaluation` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/006-evaluation/spec.md`

## Summary

Add `EvaluationResult` to the domain model layer. Implement `DeepEvalRunner` in
`infrastructure/evaluation/` using `AnswerRelevancyMetric` per-case scoring. Write
`tests/evaluation/manual_eval.py` (keyword heuristic, rich table, live LLM calls) and
`tests/evaluation/deepeval_suite.py` (DeepEval scoring, `results.json` output). Both
scripts share the same 10 hardcoded QA pairs. No new external dependencies — `deepeval`
and `rich` are already in `pyproject.toml`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: deepeval>=1.0.0, rich>=13.0.0, pydantic>=2.0.0 — all already
in `pyproject.toml`; no additions needed

**Storage**: `tests/evaluation/results.json` — written (overwritten) on each suite run

**Testing**: No pytest integration; the scripts in `tests/evaluation/` ARE the
evaluation artifacts — they are run directly as Python scripts

**Target Platform**: Local development; live OpenAI API required for both scripts

**Project Type**: Evaluation tooling + domain model extension

**Performance Goals**: N/A — evaluation runs are expected to take several minutes for
10 LLM calls

**Constraints**:
- All DeepEval imports (`LLMTestCase`, `AnswerRelevancyMetric`, `evaluate`) MUST be
  restricted to `infrastructure/evaluation/deepeval_runner.py`
- Manual eval uses keyword heuristic only — no LLM-based scoring
- `EvaluationError` raised when the DeepEval suite fails to run
- `results.json` overwritten on every run (not appended)

**Scale/Scope**: 10 hardcoded test cases; single-developer Phase 1; threshold fixed
at 0.7

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `EvaluationResult` → domain/models.py; `DeepEvalRunner` → infrastructure/evaluation/; evaluation scripts in tests/evaluation/ (outside the package, free to import from any layer) |
| II. Language and Type Safety | ✅ PASS | `EvaluationResult` fully annotated Pydantic model; `DeepEvalRunner` methods typed |
| III. Dependency & Config Management | ✅ PASS | No new dependencies; `Settings` injected from `.env` |
| IV. Code Quality and Isolation | ✅ PASS | DeepEval SDK imports restricted to `infrastructure/evaluation/deepeval_runner.py`; `EvaluationError` raised at boundary |
| V. CLI and Observability | ✅ PASS | Manual eval uses `rich.Table` for output; no bare `print()` for user-facing results |

No violations.

## Project Structure

### Documentation (this feature)

```text
specs/006-evaluation/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── evaluation-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
src/teacher_assistant/
├── domain/
│   └── models.py                              (MODIFIED: + EvaluationResult)
└── infrastructure/
    └── evaluation/
        └── deepeval_runner.py                 (NEW)

tests/evaluation/
├── manual_eval.py                             (NEW: keyword-heuristic script)
├── deepeval_suite.py                          (NEW: DeepEval scoring script)
└── results.json                               (GENERATED: written by deepeval_suite.py)
```

**Structure Decision**: Evaluation scripts live in `tests/evaluation/` as specified.
They sit outside `src/` and import freely from the application. They are run as
standalone scripts, not as pytest test cases.
