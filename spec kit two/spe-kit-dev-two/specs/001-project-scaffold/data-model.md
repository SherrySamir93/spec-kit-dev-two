# Data Model: Project Scaffold

**Feature**: 001-project-scaffold
**Date**: 2026-08-28

---

## Entity: Settings

Encapsulates all runtime configuration for the Teacher Assistant. Loaded once at
startup from environment variables and/or a local `.env` file.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `openai_api_key` | string | — | yes | Credential for the LLM provider |
| `openai_model` | string | `"gpt-4o"` | no | Model identifier to use for completions |
| `openai_temperature` | float | `0.7` | no | Sampling temperature (0.0–2.0) |
| `openai_max_tokens` | integer | `1000` | no | Maximum tokens per completion response |
| `langsmith_api_key` | string \| null | `null` | no | Credential for the observability service; feature disabled if absent |
| `langsmith_project` | string | `"teacher-assistant-phase-1"` | no | Project name used in the observability dashboard |
| `log_level` | string | `"INFO"` | no | Logging verbosity: `DEBUG`, `INFO`, `WARNING`, `ERROR` |

**Load behaviour**:
- Values are resolved from environment variables first, then from the `.env` file.
- A missing `openai_api_key` raises `ConfigurationError` before any LLM call is attempted.
- Unrecognised environment variables are silently ignored (`extra="ignore"`).

**Validation rules**:
- `openai_temperature` must be a valid float; an invalid value raises `ConfigurationError`
  at load time.
- `openai_max_tokens` must be a positive integer.
- `log_level` must be one of the accepted logging level strings; pydantic-settings
  validates this on parse.

---

## Entity: Exception Hierarchy

Four named exception types, each covering a distinct failure domain. All inherit directly
from `Exception` with a single string message.

| Class | Parent | Trigger condition |
|---|---|---|
| `LLMCallError` | `Exception` | Any failure originating from an LLM API call (network, auth, rate-limit, unexpected response) |
| `ConfigurationError` | `Exception` | Missing required configuration field or invalid field value at load time |
| `FAQLoadError` | `Exception` | Failure to locate, open, or parse the FAQ data file |
| `EvaluationError` | `Exception` | Any failure within the evaluation runner (assertion failure, harness error) |

**Constraints**:
- Zero imports in the module that declares these classes.
- Each class accepts exactly one constructor parameter: `message: str`.
- Callers catch individual types, never the base `Exception`, to avoid masking unrelated
  errors.

---

## Entity: FAQ Data Placeholder

A static JSON file at `data/faq.json` representing the initial (empty) FAQ dataset.

| Attribute | Value |
|---|---|
| Location | `data/faq.json` |
| Initial content | `[]` (empty JSON array) |
| Expected shape | Array of FAQ entry objects (structure defined in a later feature) |

**Invariant**: The file MUST exist and be valid JSON at all times. An absent or
malformed file causes `FAQLoadError` when the data loader is exercised.
