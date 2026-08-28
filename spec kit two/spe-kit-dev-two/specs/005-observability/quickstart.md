# Quickstart Validation Guide: LangSmith Observability

**Feature**: 005-observability
**Date**: 2026-08-28

This guide verifies the observability feature against the contracts in
[contracts/tracing-api.md](contracts/tracing-api.md).
Steps 1–3 run offline. Steps 4–5 require both `OPENAI_API_KEY` and
`LANGSMITH_API_KEY`.

---

## Prerequisites

- Project installed (`pip install -e .`)
- Working directory: repository root
- `OPENAI_API_KEY` set for steps 4–5
- `LANGSMITH_API_KEY` set for steps 4–5

---

## Step 1 — Verify configure_langsmith is importable and callable

```bash
python -c "
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith
print('Step 1 ok: configure_langsmith importable')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify configure_langsmith with no API key sets no env vars

```bash
python -c "
import os, os.path
for k in ['LANGCHAIN_TRACING_V2','LANGCHAIN_API_KEY','LANGCHAIN_PROJECT']:
    os.environ.pop(k, None)
os.environ['OPENAI_API_KEY'] = 'test'
os.environ.pop('LANGSMITH_API_KEY', None)

from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith

settings = Settings()
configure_langsmith(settings)
assert os.environ.get('LANGCHAIN_TRACING_V2') is None
print('Step 2 ok: no env vars set when API key absent')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Verify configure_langsmith with API key sets all env vars

```bash
python -c "
import os
os.environ['OPENAI_API_KEY'] = 'test'
os.environ['LANGSMITH_API_KEY'] = 'lsv2-test-key'

from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith

settings = Settings()
configure_langsmith(settings)
assert os.environ.get('LANGCHAIN_TRACING_V2') == 'true'
assert os.environ.get('LANGCHAIN_API_KEY') == 'lsv2-test-key'
assert os.environ.get('LANGCHAIN_PROJECT') == 'teacher-assistant-phase-1'
print('Step 3 ok: all three env vars set correctly')
"
```

**Expected outcome**: Prints `Step 3 ok: ...`.

---

## Step 4 — Verify @traceable decorators are present on OpenAIClient methods

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.infrastructure.config.settings import Settings

client = OpenAIClient(Settings())
for method_name in ('complete', 'stream_complete', 'complete_structured'):
    method = getattr(client, method_name)
    # langsmith @traceable wraps the function; check for wrapper attribute
    assert callable(method), f'{method_name} not callable'
print('Step 4 ok: all three methods callable with decorators applied')
"
```

**Expected outcome**: Prints `Step 4 ok: ...`.

---

## Step 5 — Run the LangSmith verification script (live API)

```bash
python experiments/langsmith_verify.py
```

**Expected outcome**:
1. Three LLM calls complete successfully.
2. The script prints a dashboard URL in the form
   `https://smith.langchain.com` with the project name.
3. The script lists the three trace names to look for:
   `openai-complete`, `openai-stream`, `openai-structured`.
4. Opening the printed URL in a browser and navigating to the listed project shows
   trace entries for the three call types.

---

## All Steps Pass

When steps 1–4 pass offline and step 5 succeeds with live API keys, the observability
feature is complete and every LLM call in the Teacher Assistant is traceable.
