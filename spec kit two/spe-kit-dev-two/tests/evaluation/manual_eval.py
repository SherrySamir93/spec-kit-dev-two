"""Manual keyword-heuristic evaluation script.

Run with: python tests/evaluation/manual_eval.py
Requires OPENAI_API_KEY in environment or .env file.
"""

from rich.console import Console
from rich.table import Table

from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import EvaluationResult, StudentQuestion
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

QA_PAIRS = [
    # Mathematics (2)
    {"question": "What is the Pythagorean theorem?",
     "expected_answer": "right triangle sides squares hypotenuse"},
    {"question": "How do you calculate the area of a circle?",
     "expected_answer": "pi radius squared area"},
    # Science (2)
    {"question": "What is photosynthesis?",
     "expected_answer": "plants sunlight carbon dioxide oxygen glucose"},
    {"question": "What causes a solar eclipse?",
     "expected_answer": "moon blocks sun shadow earth"},
    # History (2)
    {"question": "When did the First World War end?",
     "expected_answer": "1918 armistice November war ended"},
    {"question": "Who was the first President of the United States?",
     "expected_answer": "George Washington first president"},
    # Literature (2)
    {"question": "What is the main theme of Romeo and Juliet?",
     "expected_answer": "love tragedy family feud conflict"},
    {"question": "Who wrote the novel 1984?",
     "expected_answer": "George Orwell dystopian totalitarian"},
    # Geography (2)
    {"question": "What is the longest river in the world?",
     "expected_answer": "Nile river Africa longest"},
    {"question": "On which continent is the Sahara Desert located?",
     "expected_answer": "Africa desert largest hot"},
]


def _passed(expected: str, actual: str) -> bool:
    """Return True when at least 2 words from expected appear in actual (case-insensitive)."""
    expected_words = set(expected.lower().split())
    actual_words = set(actual.lower().split())
    return len(expected_words & actual_words) >= 2


def main() -> None:
    """Run all test cases and display a colour-coded results table."""
    settings = Settings()
    client = OpenAIClient(settings)
    use_case = AnswerQuestionUseCase(client)
    console = Console()

    results: list[EvaluationResult] = []
    for i, pair in enumerate(QA_PAIRS):
        question = StudentQuestion(content=pair["question"])
        response = use_case.execute(question)
        passed = _passed(pair["expected_answer"], response.answer)
        results.append(
            EvaluationResult(
                test_case_id=f"tc-{i + 1:03d}",
                question=pair["question"],
                expected_answer=pair["expected_answer"],
                actual_answer=response.answer,
                passed=passed,
            )
        )

    table = Table(title="Manual Evaluation Results", show_lines=True)
    table.add_column("ID", no_wrap=True)
    table.add_column("Question", max_width=40)
    table.add_column("Expected", max_width=30)
    table.add_column("Actual", max_width=30)
    table.add_column("Passed", no_wrap=True)

    for r in results:
        row_style = "green" if r.passed else "red"
        table.add_row(
            r.test_case_id,
            r.question[:40],
            r.expected_answer[:30],
            r.actual_answer[:30],
            "✅" if r.passed else "❌",
            style=row_style,
        )

    console.print(table)
    passed_count = sum(r.passed for r in results)
    console.print(f"{passed_count}/10 test cases passed")


if __name__ == "__main__":
    main()
