# Quickstart Validation Guide: LLM Core

**Feature**: 002-llm-core
**Date**: 2026-08-28

This guide describes how to verify that the LLM Core feature is correctly implemented
against the contracts in [contracts/llm-client-api.md](contracts/llm-client-api.md).
All steps require a valid `OPENAI_API_KEY` in the environment or `.env` file.

---

## Prerequisites

- Project installed (`pip install -e .`) from the scaffold cluster
- `OPENAI_API_KEY` set in environment or `.env`
- Working directory: repository root

---

## Step 1 — Verify domain models are importable and constructable

```bash
python -c "
from teacher_assistant.domain.models import StudentQuestion, TeacherAssistantResponse
q = StudentQuestion(content='What is photosynthesis?')
assert q.question_id
assert q.content == 'What is photosynthesis?'
assert q.created_at is not None
print('Step 1 ok: domain models')
"
```

**Expected outcome**: Prints `Step 1 ok: domain models`.

---

## Step 2 — Verify prompt constants are importable

```bash
python -c "
from teacher_assistant.domain.prompts import SYSTEM_PROMPT, CLASSIFICATION_PROMPT
assert isinstance(SYSTEM_PROMPT, str) and len(SYSTEM_PROMPT) > 0
assert isinstance(CLASSIFICATION_PROMPT, str) and len(CLASSIFICATION_PROMPT) > 0
print('Step 2 ok: prompt constants')
"
```

**Expected outcome**: Prints `Step 2 ok: prompt constants`.

---

## Step 3 — Verify OpenAIClient constructs without network calls

```bash
python -c "
import os; os.environ['OPENAI_API_KEY'] = os.environ.get('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
client = OpenAIClient(Settings())
assert client.last_token_count() == 0
print('Step 3 ok: client constructs, initial token count is 0')
"
```

**Expected outcome**: Prints `Step 3 ok: ...` — no network call is made.

---

## Step 4 — Verify standard completion (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

client = OpenAIClient(Settings())
messages = [{'role': 'user', 'content': 'Say hello in one word.'}]
answer = client.complete(messages, max_tokens=10)
assert isinstance(answer, str) and len(answer) > 0
assert client.last_token_count() > 0
print(f'Step 4 ok: got answer, tokens={client.last_token_count()}')
"
```

**Expected outcome**: Prints `Step 4 ok: got answer, tokens=<N>` where N > 0.

---

## Step 5 — Verify streaming completion (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

client = OpenAIClient(Settings())
messages = [{'role': 'user', 'content': 'Count to three.'}]
fragments = list(client.stream_complete(messages, temperature=0.3))
assert len(fragments) > 0
assert all(isinstance(f, str) and len(f) > 0 for f in fragments)
print(f'Step 5 ok: received {len(fragments)} non-empty fragments')
"
```

**Expected outcome**: Prints `Step 5 ok: received <N> non-empty fragments`.

---

## Step 6 — Verify Q&A use case end-to-end (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion

settings = Settings()
client = OpenAIClient(settings)
use_case = AnswerQuestionUseCase(client)
question = StudentQuestion(content='What is gravity?', subject='physics')
response = use_case.execute(question)

assert response.question_id == question.question_id
assert len(response.answer) > 0
assert response.confidence == 0.8
assert response.model_used == settings.openai_model
assert response.tokens_used > 0
assert response.sources_used == []
print('Step 6 ok: Q&A use case')
"
```

**Expected outcome**: Prints `Step 6 ok: Q&A use case`.

---

## Step 7 — Verify LLM error is wrapped as LLMCallError

```bash
python -c "
import os; os.environ['OPENAI_API_KEY'] = 'invalid-key-for-error-test'
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.domain.exceptions import LLMCallError

client = OpenAIClient(Settings())
try:
    client.complete([{'role': 'user', 'content': 'hello'}])
    print('FAIL: no error raised')
except LLMCallError:
    print('Step 7 ok: API error wrapped as LLMCallError')
except Exception as e:
    print(f'FAIL: wrong exception type {type(e).__name__}')
"
```

**Expected outcome**: Prints `Step 7 ok: API error wrapped as LLMCallError`.

---

## Step 8 — Run the parameter experiment script

```bash
python experiments/parameter_comparison.py
```

**Expected outcome**: A formatted table is printed to the terminal showing columns for
Parameter, Value, and Response Preview. At least 6 rows appear (3 temperature values +
3 max-token values).

---

## All Steps Pass

When all 8 steps succeed the LLM Core feature is complete and the project is ready for
the next feature cluster.
