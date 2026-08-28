<!--
SYNC IMPACT REPORT
Version change: (none) → 1.0.0
Added sections: All (initial creation from speckit-constitution.md)
Modified principles: N/A (initial creation)
Removed sections: N/A
Deferred TODOs: None
-->

# Teacher Assistant Phase 1 Constitution

## Core Principles

### I. Clean Architecture

Strict layer separation enforced by the dependency rule:
**Domain ← Application ← Infrastructure ← main.py**

- Domain layer MUST have zero external dependencies.
- Application layer MUST import from domain only.
- Infrastructure layer MUST implement domain interfaces defined in the domain layer.
- `main.py` is the sole composition root — it wires all dependencies and MUST NOT contain
  business logic.
- Violating the dependency direction at any layer is a blocking defect.

### II. Language and Type Safety

Python 3.11+ with mandatory type annotations and docstrings on all public surfaces.

- Type hints MUST appear on every function signature (parameters and return type).
- Docstrings MUST appear on every class and every public method.
- Files, folders, functions, and variables MUST use `snake_case`.
- Class names MUST use `PascalCase`.
- Code that omits type hints or docstrings on public surfaces MUST NOT be merged.

### III. Dependency and Configuration Management

All dependencies declared in `pyproject.toml`; all secrets loaded exclusively through
`pydantic-settings` from `.env`.

- `requirements.txt` MUST NOT be created or maintained.
- All configuration MUST be encapsulated in the `Settings` class using `pydantic-settings`.
- API keys, model names, base URLs, and environment-specific values MUST NOT be hardcoded
  anywhere in the source tree.
- The `.env` file MUST NOT be committed to version control.

### IV. Code Quality and Isolation

Business logic MUST be isolated from infrastructure; dependencies injected, never
self-instantiated inside classes.

- Dependency injection MUST be used for all external collaborators — constructors accept
  interfaces, not concrete implementations.
- All OpenAI SDK imports MUST be restricted exclusively to `infrastructure/llm/`.
- All errors originating from external services MUST be caught at the infrastructure boundary
  and re-raised as domain exceptions defined in `domain/exceptions.py`.
- No business logic MUST appear in the infrastructure layer.
- No I/O operations (file, network, stdin/stdout) MUST appear in the domain layer.

### V. CLI and Observability

All user-facing output MUST use the `rich` library; bare `print()` calls are forbidden.

- `rich.panel.Panel` MUST be used for displaying responses.
- `rich.table.Table` MUST be used for tabular data.
- `rich.prompt.Prompt.ask()` MUST be used for all user input collection.
- Every CLI loop MUST accept `"exit"` as the quit signal.
- LangSmith tracing MUST be enabled for all LLM calls to ensure observability.

## Project Structure

Standard source layout under `src/teacher_assistant/`:

```
src/teacher_assistant/
├── domain/
│   ├── models.py          # All Pydantic domain models
│   ├── interfaces.py      # Abstract base classes
│   ├── exceptions.py      # Custom domain exceptions
│   └── prompts.py         # All prompt string constants
├── application/
│   ├── use_cases/         # One file per use case
│   └── services/          # Shared stateful services
├── infrastructure/
│   ├── llm/               # OpenAI client only
│   ├── monitoring/        # LangSmith tracing
│   ├── evaluation/        # DeepEval runner
│   └── config/            # Settings class
└── main.py                # CLI entry point (composition root)
```

New modules MUST fit within this structure. Introducing new top-level packages requires a
constitution amendment.

## Technology Stack

Core runtime and integration dependencies:

| Concern | Library |
|---|---|
| Language runtime | Python 3.11+ |
| Structured outputs | Pydantic |
| Configuration | pydantic-settings |
| LLM provider | OpenAI API |
| Monitoring / tracing | LangSmith |
| Evaluation | DeepEval |
| CLI formatting | rich |

Additions to this stack MUST be justified and recorded as a constitution amendment.

## Governance

- This constitution supersedes all other conventions, patterns, or team practices.
- Any amendment MUST be documented with: the changed principle or section, the rationale,
  and a migration plan for existing code.
- All pull requests MUST verify compliance with each principle before approval.
- `CONSTITUTION_VERSION` follows semantic versioning:
  - **MAJOR**: backward-incompatible principle removal or redefinition.
  - **MINOR**: new principle or section added, or material guidance expansion.
  - **PATCH**: clarifications, wording fixes, non-semantic refinements.
- Complexity MUST be justified against project goals; YAGNI applies.

**Version**: 1.0.0 | **Ratified**: 2026-08-28 | **Last Amended**: 2026-08-28
