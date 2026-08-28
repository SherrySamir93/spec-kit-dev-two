# Evaluation API Contract

**Feature**: 006-evaluation
**Date**: 2026-08-28
**Contract type**: Python class public method surface

---

## Overview

This cluster adds `EvaluationResult` to the domain model and introduces
`DeepEvalRunner` in the infrastructure evaluation layer. The two evaluation scripts
(`manual_eval.py`, `deepeval_suite.py`) are standalone runnable scripts, not importable
library modules — they have no public contract of their own.

---

## Class: DeepEvalRunner

**Location**: `src/teacher_assistant/infrastructure/evaluation/deepeval_runner.py`

**Constructor**:

```python
DeepEvalRunner(client: OpenAIClient) -> None
```

- Creates `AnswerQuestionUseCase(client)` internally.
- MUST NOT make any network calls at construction time.

---

### Method: build_test_cases

```python
def build_test_cases(self, qa_pairs: list[dict]) -> list[LLMTestCase]
```

**Contract**:
- For each dict in `qa_pairs` (keys: `"question"`, `"expected_answer"`):
  - Creates a `StudentQuestion` from `pair["question"]`.
  - Calls `self._use_case.execute(question)` to get the actual answer.
  - Builds and returns an `LLMTestCase(input=..., actual_output=..., expected_output=...)`.
- Returns a list of `LLMTestCase` instances in the same order as `qa_pairs`.
- MUST propagate `LLMCallError` if any LLM call fails.

---

### Method: run_suite

```python
def run_suite(self, test_cases: list[LLMTestCase]) -> list[EvaluationResult]
```

**Contract**:
- Creates `AnswerRelevancyMetric(threshold=0.7)`.
- For each `LLMTestCase`, calls `metric.measure(test_case)`.
- Constructs one `EvaluationResult` per case with:
  - `passed` from `metric.is_successful()` (or equivalent success flag).
  - `score` from `metric.score`.
  - `metric_name` as `"AnswerRelevancy"`.
- Returns the list in the same order as `test_cases`.
- MUST raise `EvaluationError` if the DeepEval suite fails to run (wrapping any
  DeepEval-internal exception).
- MUST NOT expose any DeepEval types in the return value — only `EvaluationResult`.

---

## Breaking-Change Policy

Any change to `build_test_cases()` or `run_suite()` signatures or their return types
constitutes a breaking change and requires updating both evaluation scripts.
