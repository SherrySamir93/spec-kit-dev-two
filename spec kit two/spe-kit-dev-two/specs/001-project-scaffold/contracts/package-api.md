# Package API Contract: teacher_assistant

**Feature**: 001-project-scaffold
**Date**: 2026-08-28
**Contract type**: Python package public import surface

---

## Overview

`teacher_assistant` is installed as an editable package via `pip install -e .`.
This document describes the public import surface delivered by the scaffold cluster.
Subsequent feature clusters extend this surface; they MUST NOT break any import path
defined here.

---

## Importable Namespaces (post-scaffold)

### Top-level package

```python
import teacher_assistant
```

Resolves without error. No public symbols at this level in Phase 1.

---

### Domain exceptions

```python
from teacher_assistant.domain.exceptions import (
    LLMCallError,
    ConfigurationError,
    FAQLoadError,
    EvaluationError,
)
```

**Contract**:
- All four names MUST be importable from this path.
- Each MUST be a subclass of `Exception`.
- Each MUST be constructable with a single positional `str` argument:
  `LLMCallError("something went wrong")`.
- Each MUST be independently catchable:
  ```python
  try:
      raise LLMCallError("test")
  except LLMCallError:
      pass  # must not catch ConfigurationError, FAQLoadError, or EvaluationError
  ```
- This module MUST import successfully even when all optional dependencies
  (openai, langsmith, deepeval, rich) are absent.

---

### Configuration

```python
from teacher_assistant.infrastructure.config.settings import Settings
```

**Contract**:
- `Settings` MUST be instantiable with no constructor arguments when all required
  environment variables are present.
- `Settings()` MUST raise `ConfigurationError` (or a pydantic `ValidationError`
  wrapping it) when `OPENAI_API_KEY` is absent.
- The following attributes MUST be present on a successfully constructed instance:

  | Attribute | Python type |
  |---|---|
  | `openai_api_key` | `str` |
  | `openai_model` | `str` |
  | `openai_temperature` | `float` |
  | `openai_max_tokens` | `int` |
  | `langsmith_api_key` | `str \| None` |
  | `langsmith_project` | `str` |
  | `log_level` | `str` |

- `Settings` MUST accept all fields via environment variables (e.g.,
  `OPENAI_MODEL=gpt-4o-mini` overrides the default).
- `Settings` MUST load from a `.env` file at the project root when present.

---

### Sub-package availability

The following namespaces MUST be importable (they may be empty at scaffold time):

```python
import teacher_assistant.domain
import teacher_assistant.application
import teacher_assistant.application.use_cases
import teacher_assistant.application.services
import teacher_assistant.infrastructure
import teacher_assistant.infrastructure.llm
import teacher_assistant.infrastructure.monitoring
import teacher_assistant.infrastructure.evaluation
import teacher_assistant.infrastructure.config
```

---

## Breaking-Change Policy

Any removal of, or incompatible change to, an import path listed in this document
constitutes a breaking change and MUST be accompanied by a constitution amendment
recording the rationale and migration path.
