# Implementation Plan: Project Scaffold

**Branch**: `001-project-scaffold` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-project-scaffold/spec.md`

## Summary

Create the complete Python project environment for Teacher Assistant Phase 1: establish
the `src/teacher_assistant` package hierarchy with domain, application, and infrastructure
layers; declare all runtime dependencies in `pyproject.toml` using hatchling as the build
backend; implement the `Settings` class via pydantic-settings; define the four-exception
domain hierarchy with zero external imports; and provide `.env.example` and a
`data/faq.json` placeholder. No LLM calls or CLI code are part of this cluster.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: openai>=1.40.0, pydantic>=2.0.0, pydantic-settings>=2.0.0,
langsmith>=0.1.0, deepeval>=1.0.0, rich>=13.0.0, python-dotenv>=1.0.0

**Storage**: N/A — `data/faq.json` is a static placeholder file, not a managed store

**Testing**: pytest (standard; no tests authored in this cluster — scaffold only)

**Target Platform**: Local development environment; Python 3.11+ virtual environment on
any OS (Linux/macOS/Windows)

**Project Type**: Installable CLI application with `src/` layout (`pip install -e .`)

**Performance Goals**: N/A — no runtime logic in this cluster

**Constraints**: `domain/exceptions.py` must have zero imports; `pip install -e .` must
succeed in a clean environment; `.env` must never be committed to version control

**Scale/Scope**: Single-developer Phase 1 project; scaffold establishes conventions for
all subsequent feature clusters

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | Scaffold creates all four layers; dependency direction enforced by package structure alone |
| II. Language and Type Safety | ✅ PASS | `Settings` carries full type annotations; `__init__.py` files are empty — no signatures to annotate |
| III. Dependency & Config Management | ✅ PASS | This cluster IS the implementation of this principle: pyproject.toml + pydantic-settings |
| IV. Code Quality and Isolation | ✅ PASS | `domain/exceptions.py` has zero imports by hard requirement; `Settings` lives in infrastructure/config/ |
| V. CLI and Observability | ✅ PASS | No CLI code in this cluster — constitution constraint is N/A here |

No violations. Complexity Tracking section omitted (nothing to justify).

## Project Structure

### Documentation (this feature)

```text
specs/001-project-scaffold/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── package-api.md   ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (repository root)

```text
pyproject.toml
.env.example
data/
└── faq.json

src/
└── teacher_assistant/
    ├── __init__.py
    ├── domain/
    │   ├── __init__.py
    │   └── exceptions.py
    ├── application/
    │   ├── __init__.py
    │   ├── use_cases/
    │   │   └── __init__.py
    │   └── services/
    │       └── __init__.py
    └── infrastructure/
        ├── __init__.py
        ├── config/
        │   ├── __init__.py
        │   └── settings.py
        ├── llm/
        │   └── __init__.py
        ├── monitoring/
        │   └── __init__.py
        └── evaluation/
            └── __init__.py

tests/
├── __init__.py
└── evaluation/

experiments/
```

**Structure Decision**: Single-project `src/` layout matching the constitution's prescribed
folder hierarchy exactly. The `src/` layout prevents the package from being importable
without a proper install, eliminating an entire class of path-manipulation bugs.
