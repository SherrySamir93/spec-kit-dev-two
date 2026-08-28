"""LangSmith tracing verification script.

Run with: python experiments/langsmith_verify.py
Requires both OPENAI_API_KEY and LANGSMITH_API_KEY in environment or .env.
"""

from rich.console import Console
from rich.panel import Panel

from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith

SAMPLE_QUESTIONS = [
    "What is the speed of light?",
    "Why does ice float on water?",
    "How do you calculate the area of a triangle?",
]

EXPECTED_TRACE_NAMES = [
    "openai-complete",
    "openai-stream",
    "openai-structured",
]


def main() -> None:
    """Run sample LLM calls with tracing active and print dashboard instructions."""
    settings = Settings()
    configure_langsmith(settings)
    client = OpenAIClient(settings)
    use_case = AnswerQuestionUseCase(client)
    console = Console()

    console.print(Panel("LangSmith Tracing Verification", subtitle="Running sample calls..."))

    for q_text in SAMPLE_QUESTIONS:
        question = StudentQuestion(content=q_text)
        response = use_case.execute(question)
        console.print(f"[green]✓[/green] Answered: {q_text[:60]!r}")

    # Exercise stream_complete directly so openai-stream trace is also generated
    messages = [{"role": "user", "content": "Say hello briefly."}]
    tokens = list(client.stream_complete(messages, temperature=0.3))
    console.print(f"[green]✓[/green] Streamed {len(tokens)} token(s)")

    console.print()
    console.print(
        Panel(
            f"Open [link=https://smith.langchain.com]https://smith.langchain.com[/link] "
            f"and check project: [bold]{settings.langsmith_project}[/bold]\n\n"
            "Expected trace names:\n"
            + "\n".join(f"  • {name}" for name in EXPECTED_TRACE_NAMES),
            title="Verification Instructions",
        )
    )


if __name__ == "__main__":
    main()
