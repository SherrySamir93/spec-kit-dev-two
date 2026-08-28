"""Standalone classifier experiment — run with: python experiments/classifier_test.py"""

from rich.console import Console
from rich.table import Table

from teacher_assistant.application.use_cases.classify_question import ClassifyQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

SAMPLE_QUESTIONS = [
    "What is the boiling point of water at sea level?",
    "Why does the sky appear blue during the day?",
    "How do I solve a quadratic equation using the quadratic formula?",
    "Which programming language would you recommend for a beginner and why?",
    "What were the main causes of the First World War?",
]


def main() -> None:
    """Classify each sample question and display results in a rich table."""
    settings = Settings()
    client = OpenAIClient(settings)
    use_case = ClassifyQuestionUseCase(client)
    console = Console()

    table = Table(title="Question Classifier Results", show_lines=True)
    table.add_column("Question", style="cyan", max_width=50)
    table.add_column("Label", style="magenta", no_wrap=True)
    table.add_column("Confidence", style="green", no_wrap=True)
    table.add_column("Reasoning Preview", style="white", max_width=80)

    for q_text in SAMPLE_QUESTIONS:
        result = use_case.execute(StudentQuestion(content=q_text))
        table.add_row(
            q_text[:50],
            result.label,
            f"{result.confidence:.2f}",
            result.reasoning[:80],
        )

    console.print(table)


if __name__ == "__main__":
    main()
