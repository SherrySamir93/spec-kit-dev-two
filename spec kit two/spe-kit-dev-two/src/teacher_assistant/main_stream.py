"""Streaming CLI chatbot — composition root."""

import uuid

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from teacher_assistant.application.services.conversation_service import ConversationService
from teacher_assistant.domain.prompts import SYSTEM_PROMPT
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith

console = Console()


def main() -> None:
    """Run the streaming interactive chatbot loop."""
    settings = Settings()
    configure_langsmith(settings)
    client = OpenAIClient(settings)
    session_id = str(uuid.uuid4())
    svc = ConversationService(session_id)
    svc.add_turn("system", SYSTEM_PROMPT)

    console.print(Panel("Teacher Assistant — Streaming Mode", subtitle="Type 'exit' to quit"))

    while True:
        user_input = Prompt.ask("[You]")
        if not user_input.strip():
            continue
        if user_input.strip().lower() == "exit":
            console.print(Panel("Goodbye! Come back any time."))
            break

        svc.add_turn("user", user_input)
        tokens: list[str] = []
        for token in client.stream_complete(svc.get_messages()):
            console.print(token, end="", highlight=False)
            tokens.append(token)
        console.print()

        full_response = "".join(tokens)
        svc.add_turn("assistant", full_response)


if __name__ == "__main__":
    main()
