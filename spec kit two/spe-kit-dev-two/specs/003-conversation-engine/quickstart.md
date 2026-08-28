# Quickstart Validation Guide: Conversation Engine

**Feature**: 003-conversation-engine
**Date**: 2026-08-28

This guide verifies the Conversation Engine feature against the contracts in
[contracts/conversation-api.md](contracts/conversation-api.md).
Steps 1–5 run offline. Steps 6–7 require a valid `OPENAI_API_KEY`.

---

## Prerequisites

- Project installed (`pip install -e .`)
- `OPENAI_API_KEY` set in environment or `.env` for steps 6–7
- Working directory: repository root

---

## Step 1 — Verify ConversationTurn and ConversationHistory are importable

```bash
python -c "
from teacher_assistant.domain.models import ConversationTurn, ConversationHistory
t = ConversationTurn(role='user', content='Hello')
assert t.role == 'user' and t.content == 'Hello' and t.timestamp is not None
h = ConversationHistory(session_id='test-session')
assert h.session_id == 'test-session' and h.turns == [] and h.max_turns == 20
print('Step 1 ok: ConversationTurn and ConversationHistory')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify ConversationService add/get/trim/clear cycle

```bash
python -c "
from teacher_assistant.application.services.conversation_service import ConversationService

svc = ConversationService(session_id='s1', max_turns=4)
svc.add_turn('system', 'You are helpful.')
svc.add_turn('user', 'Q1')
svc.add_turn('assistant', 'A1')
svc.add_turn('user', 'Q2')
svc.add_turn('assistant', 'A2')  # should trigger trim: now 5 > max_turns=4

msgs = svc.get_messages()
assert len(msgs) == 4, f'expected 4 got {len(msgs)}'
assert msgs[0]['role'] == 'system', 'system turn must be first'
assert msgs[0]['content'] == 'You are helpful.'
print('Step 2 ok: add/trim/get — system turn preserved, oldest non-system removed')

svc.clear()
assert svc.get_messages() == []
print('Step 2 ok: clear resets history')
"
```

**Expected outcome**: Both `Step 2 ok` lines printed.

---

## Step 3 — Verify PromptTemplate render

```bash
python -c "
from teacher_assistant.domain.prompts import (
    PromptTemplate,
    SUBJECT_AWARE_PROMPT,
    GRADE_LEVEL_PROMPT,
    DETAILED_ANSWER_PROMPT,
)

# Render a custom template
t = PromptTemplate('Answer about {subject} at level {grade_level}.')
result = t.render(subject='maths', grade_level='Year 5')
assert 'maths' in result and 'Year 5' in result
print('Step 3 ok: custom template renders')

# Missing kwarg raises ValueError
try:
    t.render(subject='maths')
    print('FAIL: should have raised ValueError')
except ValueError:
    print('Step 3 ok: missing kwarg raises ValueError')

# Extra kwarg ignored
result2 = t.render(subject='science', grade_level='Year 3', extra='ignored')
assert 'science' in result2
print('Step 3 ok: extra kwarg silently ignored')
"
```

**Expected outcome**: Three `Step 3 ok` lines printed.

---

## Step 4 — Verify all three pre-defined templates render

```bash
python -c "
from teacher_assistant.domain.prompts import (
    SUBJECT_AWARE_PROMPT, GRADE_LEVEL_PROMPT, DETAILED_ANSWER_PROMPT
)
r1 = SUBJECT_AWARE_PROMPT.render(subject='biology')
r2 = GRADE_LEVEL_PROMPT.render(grade_level='Year 8')
r3 = DETAILED_ANSWER_PROMPT.render(detail_level='brief')
assert all(len(r) > 0 for r in [r1, r2, r3])
assert 'biology' in r1 and 'Year 8' in r2 and 'brief' in r3
print('Step 4 ok: all three pre-defined templates render correctly')
"
```

**Expected outcome**: Prints `Step 4 ok: ...`.

---

## Step 5 — Verify use case accepts ConversationService (offline construction)

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.application.services.conversation_service import ConversationService
import inspect

uc = AnswerQuestionUseCase(OpenAIClient(Settings()))
sig = inspect.signature(uc.execute)
assert 'conversation_service' in sig.parameters
print('Step 5 ok: execute() accepts conversation_service parameter')
"
```

**Expected outcome**: Prints `Step 5 ok: ...`.

---

## Step 6 — Run non-streaming CLI (live API)

```bash
python src/teacher_assistant/main.py
```

**Expected outcome**:
1. Welcome message displayed in a `rich.Panel`.
2. Prompt appears for user input.
3. After entering a question, the full response appears in a `rich.Panel`.
4. A follow-up question reflects the prior context.
5. Typing `exit` prints a goodbye message and exits cleanly.

---

## Step 7 — Run streaming CLI (live API)

```bash
python src/teacher_assistant/main_stream.py
```

**Expected outcome**:
1. Welcome message displayed in a `rich.Panel`.
2. After entering a question, response tokens appear one by one in real time.
3. A follow-up question reflects the prior context.
4. Typing `exit` exits cleanly.

---

## All Steps Pass

When all 7 steps succeed the Conversation Engine feature is complete and the project is
ready for the next feature cluster.
