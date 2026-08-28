# Quickstart Validation Guide: Project Scaffold

**Feature**: 001-project-scaffold
**Date**: 2026-08-28

This guide describes how to verify that the scaffold is correctly installed and all
contracts in [contracts/package-api.md](contracts/package-api.md) are satisfied.
Run these steps in order after the implementation tasks are complete.

---

## Prerequisites

- Python 3.11 or later available in the shell
- A virtual environment created and activated
- Repository cloned / working directory is the project root

---

## Step 1 — Install the project

```bash
pip install -e .
```

**Expected outcome**: Command exits with code 0. No dependency resolution errors.
All packages listed in `pyproject.toml` are installed into the virtual environment.

---

## Step 2 — Verify the top-level package is importable

```bash
python -c "import teacher_assistant; print('ok')"
```

**Expected outcome**: Prints `ok`.

---

## Step 3 — Verify the full sub-package tree is importable

```bash
python -c "
import teacher_assistant.domain
import teacher_assistant.application
import teacher_assistant.application.use_cases
import teacher_assistant.application.services
import teacher_assistant.infrastructure
import teacher_assistant.infrastructure.llm
import teacher_assistant.infrastructure.monitoring
import teacher_assistant.infrastructure.evaluation
import teacher_assistant.infrastructure.config
print('all namespaces ok')
"
```

**Expected outcome**: Prints `all namespaces ok`.

---

## Step 4 — Verify the exception hierarchy

```bash
python -c "
from teacher_assistant.domain.exceptions import (
    LLMCallError, ConfigurationError, FAQLoadError, EvaluationError
)
for cls in (LLMCallError, ConfigurationError, FAQLoadError, EvaluationError):
    e = cls('test message')
    assert isinstance(e, Exception)
    assert str(e) == 'test message'
    try:
        raise e
    except cls:
        pass
print('exception hierarchy ok')
"
```

**Expected outcome**: Prints `exception hierarchy ok`.

---

## Step 5 — Verify configuration loads from environment

```bash
OPENAI_API_KEY=test-key python -c "
from teacher_assistant.infrastructure.config.settings import Settings
s = Settings()
assert s.openai_api_key == 'test-key'
assert s.openai_model == 'gpt-4o'
assert isinstance(s.openai_temperature, float)
assert isinstance(s.openai_max_tokens, int)
assert s.langsmith_project == 'teacher-assistant-phase-1'
print('settings ok')
"
```

**Expected outcome**: Prints `settings ok`.

---

## Step 6 — Verify configuration fails cleanly without required key

```bash
python -c "
import os
os.environ.pop('OPENAI_API_KEY', None)
try:
    from teacher_assistant.infrastructure.config.settings import Settings
    s = Settings()
    print('FAIL — should have raised')
except Exception as e:
    print(f'config error raised as expected: {type(e).__name__}')
"
```

**Expected outcome**: Prints `config error raised as expected: ValidationError` (or
`ConfigurationError` if the Settings class wraps it).

---

## Step 7 — Verify `.env.example` exists and contains all required keys

```bash
python -c "
keys = [
    'OPENAI_API_KEY', 'OPENAI_MODEL', 'OPENAI_TEMPERATURE',
    'OPENAI_MAX_TOKENS', 'LANGSMITH_API_KEY', 'LANGSMITH_PROJECT', 'LOG_LEVEL'
]
with open('.env.example') as f:
    content = f.read()
missing = [k for k in keys if k not in content]
if missing:
    print(f'FAIL — missing keys: {missing}')
else:
    print('env.example ok')
"
```

**Expected outcome**: Prints `env.example ok`.

---

## Step 8 — Verify `data/faq.json` placeholder

```bash
python -c "
import json
with open('data/faq.json') as f:
    data = json.load(f)
assert data == [], f'expected [], got {data!r}'
print('faq.json ok')
"
```

**Expected outcome**: Prints `faq.json ok`.

---

## All Steps Pass

When all eight steps succeed the scaffold is complete and the project is ready for the
next feature cluster.
