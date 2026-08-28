# Tracing API Contract

**Feature**: 005-observability
**Date**: 2026-08-28
**Contract type**: Python function public surface

---

## Overview

This cluster adds one new public function (`configure_langsmith`) and modifies three
existing `OpenAIClient` methods with decorators. No method signatures or return types
change — all modifications are transparent to existing callers.

---

## Function: configure_langsmith

**Location**: `src/teacher_assistant/infrastructure/monitoring/langsmith_tracer.py`

```python
def configure_langsmith(settings: Settings) -> None
```

**Contract**:
- When `settings.langsmith_api_key` is non-empty: sets the three LangSmith environment
  variables (`LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`) and
  returns.
- When `settings.langsmith_api_key` is falsy (`None` or `""`): returns immediately
  without setting any environment variables and without raising any exception.
- MUST NOT make any network calls.
- MUST NOT import any LangSmith symbols at module level that would fail if the
  `langsmith` package is somehow missing — guarded by existing `pyproject.toml`
  dependency.

**Callers**:
- `src/teacher_assistant/main.py` — called once after `Settings()` is created
- `src/teacher_assistant/main_stream.py` — called once after `Settings()` is created

---

## Modified: OpenAIClient methods (decorator additions)

**Location**: `src/teacher_assistant/infrastructure/llm/openai_client.py`

The following three methods gain a `@traceable` decorator. All existing contracts from
cluster 002 and 004 remain unchanged.

| Method | Decorator | Trace name in dashboard |
|---|---|---|
| `complete()` | `@traceable(name="openai-complete")` | `openai-complete` |
| `stream_complete()` | `@traceable(name="openai-stream")` | `openai-stream` |
| `complete_structured()` | `@traceable(name="openai-structured")` | `openai-structured` |

**Contract additions**:
- When tracing is active (env vars set): each call produces one trace entry in
  LangSmith with the corresponding name.
- When tracing is inactive (env vars absent): calls behave exactly as before with no
  performance overhead beyond the decorator wrapper's negligible cost.
- Trace upload failures MUST NOT propagate to the caller — the method return value
  is unaffected.
- Method signatures, return types, and exception behaviour are **unchanged**.

---

## Breaking-Change Policy

`configure_langsmith()` accepts `Settings` — any change to its signature requires
updating both CLI callers. Changes to the three trace names would affect dashboard
queries and are considered breaking changes requiring documentation.
