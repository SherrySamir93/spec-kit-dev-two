# Research: LangSmith Observability

**Feature**: 005-observability
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: configure_langsmith() Uses os.environ

**Decision**: `configure_langsmith(settings: Settings) -> None` sets three environment
variables via `os.environ`:
- `LANGCHAIN_TRACING_V2 = "true"`
- `LANGCHAIN_API_KEY = settings.langsmith_api_key`
- `LANGCHAIN_PROJECT = settings.langsmith_project`

If `not settings.langsmith_api_key` (covers both `None` and empty string), the
function returns immediately without setting any variables.

**Rationale**: The `langsmith` library reads these three specific environment variable
names at trace-execution time. Setting them via `os.environ` before the first LLM call
is the standard, zero-dependency way to activate tracing. Using `not key` treats `None`
and `""` identically, matching the spec requirement.

**Alternatives considered**:
- Pass settings directly to a `LangSmithClient`: requires a persistent client object;
  `@traceable` reads env vars automatically so this is unnecessary
- Use a `dotenv` overwrite: `python-dotenv` is already a dependency but is meant for
  reading `.env` files, not for runtime env-var assignment

---

## Decision 2: @traceable Decorator Placement

**Decision**: Apply `@traceable(name="...")` directly to the three `OpenAIClient`
methods in `openai_client.py`. Import `traceable` from `langsmith` in that file.

The tracing *configuration* remains exclusively in `infrastructure/monitoring/`. The
decorator is an annotation-only import in `infrastructure/llm/` — it adds no logic,
state, or monitoring policy to the LLM module.

**Rationale**: The spec explicitly states "Decorator imported: `from langsmith import
traceable`" in the OpenAIClient context. The alternative — a tracing wrapper class in
`infrastructure/monitoring/` that delegates to `OpenAIClient` — adds an unnecessary
indirection layer and complicates the interface contract. Keeping the decorator in the
LLM module is pragmatic and the tracing concern is still isolated to infrastructure.

**Alternatives considered**:
- `TracingOpenAIClient` wrapper in infrastructure/monitoring/: adds a proxy class with
  no other purpose; complicates dependency injection
- Monkey-patching methods at startup: fragile; hard to type-check

---

## Decision 3: @traceable Graceful Degradation

**Decision**: No explicit try/except is needed around traced calls. The `langsmith`
library's `@traceable` decorator is designed to fail silently when the LangSmith
service is unreachable or when the API key is invalid — it logs a warning internally
and returns the original function's result unmodified.

**Rationale**: LangSmith's own documentation states that tracing failures do not
propagate to the caller. This satisfies FR-005 (application MUST NOT crash on tracing
failure) without any additional error handling code.

**Alternatives considered**:
- Wrap each traced call in try/except: redundant and clutters the code with
  observability concerns that belong to the library, not the application

---

## Decision 4: Trace Names

**Decision**:
- `@traceable(name="openai-complete")` on `complete()`
- `@traceable(name="openai-stream")` on `stream_complete()`
- `@traceable(name="openai-structured")` on `complete_structured()`

**Rationale**: Distinct, lowercase, hyphenated names match the spec exactly and make
each call type identifiable independently in the LangSmith dashboard. Using the same
name for all three would merge them into one trace category, losing per-method
visibility.

---

## Decision 5: CLI Startup Integration

**Decision**: In both `main.py` and `main_stream.py`, call `configure_langsmith(settings)`
immediately after creating the `Settings()` instance and before creating the
`OpenAIClient`. This guarantees env vars are set before the first potential LLM call.

**Rationale**: The `OpenAIClient` constructor does not make LLM calls, but placing
`configure_langsmith()` between `Settings()` and `OpenAIClient()` makes the startup
order unambiguous. The `@traceable` decorator reads env vars at call time, so the order
only matters relative to the first actual LLM call — but placing it before
`OpenAIClient()` is the most defensive position.

**Alternatives considered**:
- Call `configure_langsmith()` inside `OpenAIClient.__init__()`: moves tracing
  configuration into infrastructure/llm/, violating the monitoring-layer principle
- Call lazily on first LLM call: risks missing very early calls; more complex flow
