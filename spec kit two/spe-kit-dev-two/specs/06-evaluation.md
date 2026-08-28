# Spec: Evaluation Suite

## Overview
Build a two-tier evaluation system: a manual keyword-based
evaluation script for quick checks and a formal DeepEval
automated test suite for answer quality measurement.

## Behaviour

### Evaluation Domain Model
- EvaluationResult in domain/models.py:
  test_case_id: str
  question: str
  expected_answer: str
  actual_answer: str
  passed: bool
  score: float | None = None
  metric_name: str | None = None
  evaluated_at: datetime

### Manual Evaluation Script
- tests/evaluation/manual_eval.py contains 10 hardcoded
  test cases as list of dicts:
  {"question": str, "expected_answer": str}
- Questions cover: mathematics, science, history,
  literature, geography — 2 per subject
- Script instantiates AnswerQuestionUseCase with
  real Settings loaded from .env
- For each test case:
  creates StudentQuestion from question string
  calls AnswerQuestionUseCase.execute()
  passed = True if at least 2 words from expected_answer
    appear in actual_answer (case insensitive)
  creates EvaluationResult
- Results printed as rich Table:
  ID, Question (40 chars), Expected (30 chars),
  Actual (30 chars), Passed (✅ or ❌)
- Summary line: "X/10 test cases passed"
- Green row styling for passed, red for failed

### DeepEval Runner
- DeepEvalRunner in
  infrastructure/evaluation/deepeval_runner.py
- DeepEvalRunner.__init__(client: OpenAIClient) -> None
- DeepEvalRunner.build_test_cases(
    qa_pairs: list[dict]) -> list[LLMTestCase]
  for each pair: creates StudentQuestion,
  calls AnswerQuestionUseCase.execute(),
  builds LLMTestCase with:
    input = question string
    actual_output = TeacherAssistantResponse.answer
    expected_output = expected_answer from pair
- DeepEvalRunner.run_suite(
    test_cases: list[LLMTestCase]) -> list[EvaluationResult]
  runs AnswerRelevancyMetric(threshold=0.7) on all cases
  converts DeepEval results to EvaluationResult models
  returns list of EvaluationResult

### DeepEval Test Suite
- tests/evaluation/deepeval_suite.py contains:
  10 test cases as list of dicts with question and
  expected_answer keys — same questions as manual eval
  run_evaluation() function that:
    instantiates DeepEvalRunner with real Settings
    calls build_test_cases() then run_suite()
    saves results to tests/evaluation/results.json
      with timestamp and all scores
    prints summary: avg score, X/10 above threshold
- if __name__ == "__main__": calls run_evaluation()

### Results Format
- tests/evaluation/results.json structure:
  {
    "run_at": "ISO timestamp",
    "total": 10,
    "passed": N,
    "pass_rate": float,
    "results": [list of EvaluationResult dicts]
  }

## Implementation Notes
- DeepEval LLMTestCase imported from deepeval.test_case
- AnswerRelevancyMetric imported from deepeval.metrics
- deepeval.evaluate() runs the full suite
- results.json overwritten on each run
- EvaluationError raised if DeepEval suite fails to run

## Constraints
- DeepEval imports restricted to
  infrastructure/evaluation/ only
- Do not mix DeepEval test cases with pytest test cases
- Manual eval uses keyword heuristic only —
  no LLM-based scoring

## Out of Scope
- FaithfulnessMetric (added in Phase 2)
- CI/CD integration (added in Phase 5)
- Ragas evaluation (added in Phase 2)