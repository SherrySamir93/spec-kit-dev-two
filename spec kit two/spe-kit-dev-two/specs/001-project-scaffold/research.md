# Research: Project Scaffold

**Feature**: 001-project-scaffold
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: Build Backend

**Decision**: Use hatchling as the build backend.

**Rationale**: hatchling is a modern, PEP 517-compliant build backend with minimal
configuration. The `src/` layout is natively supported via
`[tool.hatch.build.targets.wheel] packages = ["src/teacher_assistant"]`.
It requires no `setup.py` or `MANIFEST.in`.

**Alternatives considered**:
- setuptools: More configuration boilerplate required; older API surface
- flit: Simpler but less flexible for future packaging needs

---

## Decision 2: pydantic-settings v2 Configuration Pattern

**Decision**: Use `SettingsConfigDict(env_file=".env", extra="ignore")` with
`BaseSettings` from `pydantic_settings`.

**Rationale**: pydantic-settings v2 separates settings configuration into
`SettingsConfigDict` (replacing the inner `Config` class from v1). The `extra="ignore"`
directive silently drops any `.env` variables not declared on the model, preventing
load failures when environment files contain unrelated keys. The `env_file=".env"` enables
local development without requiring environment variables to be set at the shell level.

**Alternatives considered**:
- python-dotenv alone: Works but provides no type validation or field defaults
- pydantic-settings v1 (inner Config class): Deprecated; not compatible with pydantic v2

---

## Decision 3: Exception Hierarchy Design

**Decision**: Four standalone exception classes — `LLMCallError`, `ConfigurationError`,
`FAQLoadError`, `EvaluationError` — each inheriting directly from `Exception` with a
single `message: str` constructor parameter forwarded to `super().__init__(message)`.
Zero imports in `domain/exceptions.py`.

**Rationale**: Direct `Exception` inheritance keeps the hierarchy flat and eliminates any
shared base class that would force callers to import an additional symbol. Each type is
independently catchable. The zero-import constraint is satisfied because `Exception` is a
Python built-in.

**Alternatives considered**:
- Common base class `TeacherAssistantError(Exception)`: Adds a shared catch point but
  requires callers to import one more symbol; unnecessary for four types
- Dataclass-based exceptions: More verbose; no advantage for simple message-only errors

---

## Decision 4: Dependency Version Pinning Strategy

**Decision**: Use `>=` minimum-version pins for all dependencies in `pyproject.toml`
(e.g., `openai>=1.40.0`).

**Rationale**: A Phase 1 development project benefits from receiving patch and minor
updates automatically. Upper bounds add maintenance overhead without a concrete
compatibility problem to solve. Lock files (`requirements.txt` from `pip freeze` or a
tool like `pip-tools`) handle reproducibility during development without constraining the
package's declared requirements.

**Note**: `requirements.txt` MUST NOT be created per the constitution. Developers use
`pip install -e .` directly. If reproducibility is required, `pip freeze` into a
developer-local file is acceptable but not committed.

**Alternatives considered**:
- Exact pins (`==`): Prevents automatic security updates; too restrictive for a dev project
- Compatibility pins (`~=`): Middle ground, acceptable but `>=` is standard for libraries

---

## Decision 5: data/faq.json Placeholder

**Decision**: Initialize as `[]` (empty JSON array).

**Rationale**: An empty array is the minimal valid JSON that a FAQ loader would read
without error. It allows data-loading code paths to be exercised (returning an empty
collection) without requiring real data to be present. Future features populate this file.

**Alternatives considered**:
- `{}`: Empty object; wrong shape for a list of FAQ entries
- Omit file: Would cause `FAQLoadError` on first load; confusing for scaffold validation
