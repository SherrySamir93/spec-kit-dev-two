"""Standalone parameter comparison experiment.

Run with: python experiments/parameter_comparison.py
Requires OPENAI_API_KEY in environment or .env file.
"""

from rich.console import Console
from rich.table import Table

from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient


def main() -> None:
    """Sweep temperature and max_tokens values and display results in a rich table."""
    settings = Settings()
    client = OpenAIClient(settings)
    console = Console()

    test_question = "Explain what a food chain is."
    messages = [{"role": "user", "content": test_question}]

    table = Table(title="Parameter Comparison", show_lines=True)
    table.add_column("Parameter", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta", no_wrap=True)
    table.add_column("Response Preview (first 100 chars)", style="white")

    for temp in [0.1, 0.7, 1.4]:
        result = client.complete(messages, temperature=temp, max_tokens=200)
        table.add_row("temperature", str(temp), result[:100])

    for max_tok in [50, 200, 500]:
        result = client.complete(messages, max_tokens=max_tok)
        table.add_row("max_tokens", str(max_tok), result[:100])

    console.print(table)


if __name__ == "__main__":
    main()
