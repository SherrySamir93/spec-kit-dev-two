# Data Model: Evaluation Suite

**Feature**: 006-evaluation
**Date**: 2026-08-28

---

## Entity: EvaluationResult

A structured record of one evaluated test case. Returned by `DeepEvalRunner.run_suite()`
and created inline by `manual_eval.py`.

| Field | Type | Default | Required | Description |
|---|---|---|---|---|
| `test_case_id` | `str` | — | yes | Unique identifier for the test case (e.g., `"tc-001"`) |
| `question` | `str` | — | yes | The original question string submitted to the assistant |
| `expected_answer` | `str` | — | yes | The reference answer used to evaluate the actual output |
| `actual_answer` | `str` | — | yes | The answer returned by the assistant for this question |
| `passed` | `bool` | — | yes | Whether the test case met the evaluation criterion |
| `score` | `float \| None` | `None` | no | Numeric quality score from the metric; absent for keyword-only evaluation |
| `metric_name` | `str \| None` | `None` | no | Name of the metric used; `None` for keyword heuristic |
| `evaluated_at` | `datetime` | `utcnow()` | auto | UTC timestamp when the evaluation was performed |

**Invariants**:
- `passed` is `True` when the evaluation criterion is met (≥2 keyword matches, or
  metric score ≥ threshold).
- `score` and `metric_name` are both set or both `None`.
- `evaluated_at` is set at construction time.

---

## Shared Test Cases

Ten QA pairs used by both evaluation scripts, covering five subjects (2 per subject):

| Subject | Example Question Type |
|---|---|
| Mathematics | Factual / Procedural |
| Science | Factual / Conceptual |
| History | Factual |
| Literature | Conceptual |
| Geography | Factual |

The exact questions and expected answers are defined in the scripts; they are hardcoded
and identical in both `manual_eval.py` and `deepeval_suite.py`.

---

## results.json Structure

Written by `deepeval_suite.py` to `tests/evaluation/results.json` after each run.
Overwritten on every execution.

```json
{
  "run_at": "<ISO 8601 timestamp>",
  "total": 10,
  "passed": "<integer>",
  "pass_rate": "<float 0.0–1.0>",
  "results": [
    {
      "test_case_id": "tc-001",
      "question": "...",
      "expected_answer": "...",
      "actual_answer": "...",
      "passed": true,
      "score": 0.85,
      "metric_name": "AnswerRelevancy",
      "evaluated_at": "<ISO 8601 timestamp>"
    }
  ]
}
```

---

## Evaluation Flow Diagram

```
Shared QA pairs (10 × {question, expected_answer})
          │
          ├──────────────────────────────────────────┐
          ▼                                          ▼
  manual_eval.py                          deepeval_suite.py
  AnswerQuestionUseCase.execute()         DeepEvalRunner.build_test_cases()
          │                                          │
          ▼                                          ▼
  Keyword heuristic                       LLMTestCase + AnswerRelevancyMetric
  (≥2 words match)                        metric.measure(test_case)
          │                                          │
          ▼                                          ▼
  EvaluationResult                        EvaluationResult
  (score=None, metric_name=None)          (score=float, metric_name="AnswerRelevancy")
          │                                          │
          ▼                                          ▼
  rich.Table + summary                    results.json + summary
```
