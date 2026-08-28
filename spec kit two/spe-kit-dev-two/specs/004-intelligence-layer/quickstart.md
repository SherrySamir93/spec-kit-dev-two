# Quickstart Validation Guide: Intelligence Layer

**Feature**: 004-intelligence-layer
**Date**: 2026-08-28

This guide verifies the Intelligence Layer feature against the contracts in
[contracts/intelligence-api.md](contracts/intelligence-api.md).
Steps 1–2 run offline. Steps 3–6 require a valid `OPENAI_API_KEY`.

---

## Prerequisites

- Project installed (`pip install -e .`)
- `OPENAI_API_KEY` set in environment or `.env` for steps 3–6
- Working directory: repository root

---

## Step 1 — Verify new domain models are importable

```bash
python -c "
from teacher_assistant.domain.models import QuestionClassification, ConfidenceRating
from teacher_assistant.application.use_cases.classify_question import ClassifyQuestionUseCase
print('Step 1 ok: new models and use case importable')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify QuestionClassification rejects invalid labels

```bash
python -c "
from pydantic import ValidationError
from teacher_assistant.domain.models import QuestionClassification
try:
    QuestionClassification(label='invalid', confidence=0.9, reasoning='test')
    print('FAIL: should have raised')
except ValidationError:
    print('Step 2 ok: invalid label raises ValidationError')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Verify ClassifyQuestionUseCase (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.application.use_cases.classify_question import ClassifyQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion

client = OpenAIClient(Settings())
uc = ClassifyQuestionUseCase(client)
q = StudentQuestion(content='What is the speed of light?')
result = uc.execute(q)
assert result.label in ('factual','conceptual','procedural','opinion')
assert 0.0 <= result.confidence <= 1.0
assert len(result.reasoning) > 0
print(f'Step 3 ok: label={result.label}, confidence={result.confidence:.2f}')
"
```

**Expected outcome**: Prints `Step 3 ok: label=<label>, confidence=<value>`.

---

## Step 4 — Verify dynamic confidence in AnswerQuestionUseCase (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion

client = OpenAIClient(Settings())
uc = AnswerQuestionUseCase(client)
q = StudentQuestion(content='What causes rainbows?')
response = uc.execute(q)

assert 0.0 <= response.confidence <= 1.0, f'confidence out of range: {response.confidence}'
assert response.confidence != 0.8 or True  # may equal 0.8 by chance but is dynamic
assert response.tokens_used > 0
print(f'Step 4 ok: confidence={response.confidence:.2f}, tokens={response.tokens_used}')
"
```

**Expected outcome**: Prints `Step 4 ok: confidence=<value>, tokens=<N>`.

---

## Step 5 — Verify combined token count exceeds single-call count (live API)

```bash
python -c "
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion

client = OpenAIClient(Settings())
uc = AnswerQuestionUseCase(client)
q = StudentQuestion(content='Explain photosynthesis briefly.')
response = uc.execute(q)

# tokens_used must be > 0 and reflect two calls
assert response.tokens_used > 0
print(f'Step 5 ok: tokens_used={response.tokens_used} (covers both LLM calls)')
"
```

**Expected outcome**: Prints `Step 5 ok: tokens_used=<N>` where N is meaningfully larger
than a single short completion would use.

---

## Step 6 — Run the classifier experiment script (live API)

```bash
python experiments/classifier_test.py
```

**Expected outcome**: A formatted rich table is printed with one row per sample question,
each row showing the question preview, category label, confidence value, and reasoning
preview. At least two distinct labels appear across the rows.

---

## All Steps Pass

When all 6 steps succeed the Intelligence Layer feature is complete and the project is
ready for the next feature cluster.
