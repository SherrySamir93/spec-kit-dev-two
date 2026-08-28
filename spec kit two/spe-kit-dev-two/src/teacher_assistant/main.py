"""Non-streaming CLI chatbot — composition root."""

import uuid

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from teacher_assistant.application.services.conversation_service import ConversationService
from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.models import StudentQuestion
from teacher_assistant.domain.prompts import SYSTEM_PROMPT
from teacher_assistant.infrastructure.config.settings import Settings
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient
from teacher_assistant.infrastructure.monitoring.langsmith_tracer import configure_langsmith

console = Console()


def main() -> None:
    """Run the non-streaming interactive chatbot loop."""
    settings = Settings()
    configure_langsmith(settings)
    client = OpenAIClient(settings)
    use_case = AnswerQuestionUseCase(client)
    session_id = str(uuid.uuid4())
    svc = ConversationService(session_id)
    svc.add_turn("system", SYSTEM_PROMPT)

    console.print(Panel("Teacher Assistant — Phase 1", subtitle="Type 'exit' to quit"))

    while True:
        user_input = Prompt.ask("[You]")
        if not user_input.strip():
            continue
        if user_input.strip().lower() == "exit":
            console.print(Panel("Goodbye! Come back any time."))
            break

        question = StudentQuestion(content=user_input)
        response = use_case.execute(question, conversation_service=svc)
        console.print(Panel(response.answer, title="Teacher Assistant"))


if __name__ == "__main__":
    main()
