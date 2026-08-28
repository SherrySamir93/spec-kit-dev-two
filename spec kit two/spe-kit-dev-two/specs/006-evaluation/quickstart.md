# Quickstart Validation Guide: Evaluation Suite

**Feature**: 006-evaluation
**Date**: 2026-08-28

This guide verifies the Evaluation Suite against the contracts in
[contracts/evaluation-api.md](contracts/evaluation-api.md).
Steps 1–2 run offline. Steps 3–4 require a valid `OPENAI_API_KEY`.

---

## Prerequisites

- Project installed (`pip install -e .`)
- `OPENAI_API_KEY` set for steps 3–4
- Working directory: repository root

---

## Step 1 — Verify EvaluationResult model is importable and constructable

```bash
python -c "
from teacher_assistant.domain.models import EvaluationResult
from datetime import datetime

r = EvaluationResult(
    test_case_id='tc-001',
    question='What is 2+2?',
    expected_answer='4',
    actual_answer='The answer is 4.',
    passed=True,
)
assert r.score is None
assert r.metric_name is None
assert r.evaluated_at is not None
print('Step 1 ok: EvaluationResult constructable with optional fields absent')
"
```

**Expected outcome**: Prints `Step 1 ok: ...`.

---

## Step 2 — Verify DeepEvalRunner is importable

```bash
python -c "
import os; os.environ.setdefault('OPENAI_API_KEY', 'test')
from teacher_assistant.infrastructure.evaluation.deepeval_runner import DeepEvalRunner
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.infrastructure.config.settings import Settings
runner = DeepEvalRunner(OpenAIClient(Settings()))
print('Step 2 ok: DeepEvalRunner constructs without network calls')
"
```

**Expected outcome**: Prints `Step 2 ok: ...`.

---

## Step 3 — Run the manual evaluation script (live API)

```bash
python tests/evaluation/manual_eval.py
```

**Expected outcome**:
1. A rich table appears with exactly 10 rows — one per test case.
2. Each row shows the test case ID, question excerpt, expected answer excerpt, actual
   answer excerpt, and a ✅ or ❌ indicator.
3. A summary line appears: `X/10 test cases passed`.
4. Passed rows are styled green; failed rows are styled red.

---

## Step 4 — Run the automated evaluation suite (live API)

```bash
python tests/evaluation/deepeval_suite.py
```

**Expected outcome**:
1. The suite completes without error.
2. A `tests/evaluation/results.json` file is created (or overwritten).
3. The JSON file contains `run_at`, `total`, `passed`, `pass_rate`, and `results`.
4. `results` has exactly 10 entries, each with all `EvaluationResult` fields.
5. A summary is printed to the console showing the average score and the count of
   cases above the threshold.

---

## Step 5 — Verify results.json is overwritten on a second run

```bash
python tests/evaluation/deepeval_suite.py
```

**Expected outcome**: The `run_at` timestamp in `tests/evaluation/results.json` is
later than after the first run, confirming the file was overwritten and not appended.

---

## All Steps Pass

When steps 1–2 pass offline and steps 3–5 succeed with a live API key, the Evaluation
Suite feature is complete.
