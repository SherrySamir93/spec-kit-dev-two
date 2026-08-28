"""DeepEval-based evaluation runner — restricted to infrastructure/evaluation/."""

from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase

from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.exceptions import EvaluationError
from teacher_assistant.domain.models import EvaluationResult, StudentQuestion
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient


class DeepEvalRunner:
    """Builds LLMTestCases and scores them with DeepEval metrics."""

    def __init__(self, client: OpenAIClient) -> None:
        """Initialise with an OpenAIClient; creates the use case internally."""
        self._use_case = AnswerQuestionUseCase(client)

    def build_test_cases(self, qa_pairs: list[dict]) -> list[LLMTestCase]:
        """Call the use case for each pair and return a list of LLMTestCase instances."""
        cases: list[LLMTestCase] = []
        for pair in qa_pairs:
            question = StudentQuestion(content=pair["question"])
            response = self._use_case.execute(question)
            cases.append(
                LLMTestCase(
                    input=pair["question"],
                    actual_output=response.answer,
                    expected_output=pair["expected_answer"],
                )
            )
        return cases

    def run_suite(self, test_cases: list[LLMTestCase]) -> list[EvaluationResult]:
        """Score each test case with AnswerRelevancyMetric and return EvaluationResult list."""
        metric = AnswerRelevancyMetric(threshold=0.7)
        results: list[EvaluationResult] = []
        for i, case in enumerate(test_cases):
            try:
                metric.measure(case)
            except Exception as exc:
                raise EvaluationError(f"DeepEval metric failed on case {i + 1}: {exc}") from exc
            results.append(
                EvaluationResult(
                    test_case_id=f"tc-{i + 1:03d}",
                    question=case.input,
                    expected_answer=case.expected_output or "",
                    actual_answer=case.actual_output,
                    passed=metric.is_successful(),
                    score=metric.score,
                    metric_name="AnswerRelevancy",
                )
            )
        return results
