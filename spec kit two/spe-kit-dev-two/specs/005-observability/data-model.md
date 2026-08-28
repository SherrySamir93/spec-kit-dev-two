# Data Model: LangSmith Observability

**Feature**: 005-observability
**Date**: 2026-08-28

---

## Configuration Entity: TraceConfiguration

Represents the set of environment variables required to activate LangSmith tracing.
There is no persistent object — the configuration is applied as OS-level environment
variables at startup by `configure_langsmith()`.

| Variable | Value | Source |
|---|---|---|
| `LANGCHAIN_TRACING_V2` | `"true"` | Hardcoded — activates LangSmith v2 tracing |
| `LANGCHAIN_API_KEY` | `settings.langsmith_api_key` | `Settings.langsmith_api_key` |
| `LANGCHAIN_PROJECT` | `settings.langsmith_project` | `Settings.langsmith_project` |

**Activation rule**:
- If `settings.langsmith_api_key` is falsy (`None` or `""`): no variables are set and
  tracing is silently disabled for the session.
- If `settings.langsmith_api_key` is a non-empty string: all three variables are set
  and tracing is active for all subsequent decorated LLM calls.

---

## Trace Records (LangSmith-managed)

The following trace records are created in the LangSmith cloud per instrumented call.
These are not application-managed entities — they are produced by the `@traceable`
decorator automatically.

| Trace Name | Source Method | Captures |
|---|---|---|
| `openai-complete` | `OpenAIClient.complete()` | input messages, output text, model params, token usage |
| `openai-stream` | `OpenAIClient.stream_complete()` | input messages, streamed output fragments, model params |
| `openai-structured` | `OpenAIClient.complete_structured()` | input messages, parsed structured output, model params, token usage |

**Note**: Trace records are uploaded asynchronously by the `langsmith` library.
The application does not wait for upload completion before returning results.

---

## Settings Fields (existing — used by this feature)

Both fields already exist on `Settings` from cluster 001:

| Field | Type | Default | Role in tracing |
|---|---|---|---|
| `langsmith_api_key` | `str \| None` | `None` | Activates tracing when non-empty; absent or empty disables it |
| `langsmith_project` | `str` | `"teacher-assistant-phase-1"` | Groups all traces under this project name in the dashboard |
