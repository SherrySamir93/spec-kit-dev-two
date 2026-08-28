# Implementation Plan: LangSmith Observability

**Branch**: `005-observability` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/005-observability/spec.md`

## Summary

Add `configure_langsmith(settings)` to `infrastructure/monitoring/langsmith_tracer.py`
to set the three LangSmith environment variables at startup. Apply the `@traceable`
decorator to `OpenAIClient.complete()`, `stream_complete()`, and `complete_structured()`
with distinct trace names. Call `configure_langsmith()` from both CLI entry points
before the chat loop. Add a `langsmith_verify.py` experiment script. No new external
dependencies — `langsmith>=0.1.0` is already in `pyproject.toml`.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: langsmith>=0.1.0 — already in `pyproject.toml`; no additions
needed

**Storage**: N/A — traces are sent to LangSmith cloud; no local storage

**Testing**: No tests requested in this feature

**Target Platform**: Local CLI + LangSmith cloud service (optional); application must
work correctly when the service is absent

**Project Type**: Observability instrumentation — transparent to all existing callers

**Performance Goals**: Async trace upload; zero blocking impact on LLM call latency

**Constraints**:
- LangSmith configuration logic MUST live in `infrastructure/monitoring/`
- `@traceable` decorator MUST be applied only to `OpenAIClient` methods (infrastructure
  layer) — not to use cases
- Application MUST NOT crash or raise on any tracing failure
- Empty string API key MUST be treated identically to absent (falsy check)

**Decorator placement note**: The spec explicitly places `from langsmith import traceable`
inside `openai_client.py`. This creates a limited langsmith import in `infrastructure/llm/`
alongside the monitoring layer. The configuration function and all tracing policy remain
in `infrastructure/monitoring/`; the decorator is an annotation-only import in
`infrastructure/llm/`.

**Scale/Scope**: Single-developer Phase 1; optional tracing that degrades silently

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `configure_langsmith()` → infrastructure/monitoring/; `@traceable` on infrastructure/llm/ methods only; CLI entry points call configure at startup |
| II. Language and Type Safety | ✅ PASS | `configure_langsmith(settings: Settings) -> None` fully annotated; `@traceable` adds no signature changes |
| III. Dependency & Config Management | ✅ PASS | `langsmith` already declared; no hardcoded keys; API key read from `Settings` |
| IV. Code Quality and Isolation | ✅ PASS | Tracing transparent to all callers; no signature or return-type changes; `@traceable` is an annotation |
| V. CLI and Observability | ✅ PASS | This cluster fulfils the constitution's "LangSmith tracing MUST be enabled for all LLM calls" requirement |

No violations.

## Project Structure

### Documentation (this feature)

```text
specs/005-observability/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── tracing-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
src/teacher_assistant/
├── infrastructure/
│   ├── monitoring/
│   │   └── langsmith_tracer.py                (NEW)
│   └── llm/
│       └── openai_client.py                   (MODIFIED: + @traceable on 3 methods)
├── main.py                                    (MODIFIED: + configure_langsmith() call)
└── main_stream.py                             (MODIFIED: + configure_langsmith() call)

experiments/
└── langsmith_verify.py                        (NEW)
```

**Structure Decision**: All changes are additive and backward-compatible. The monitoring
module (`langsmith_tracer.py`) is created for the first time, fulfilling the scaffold's
reserved `infrastructure/monitoring/` package.
