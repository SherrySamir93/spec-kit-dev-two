"""Use case: answer a student question using the LLM client."""

from __future__ import annotations

from typing import TYPE_CHECKING

from teacher_assistant.domain.models import (
    ConfidenceRating,
    StudentQuestion,
    TeacherAssistantResponse,
)
from teacher_assistant.domain.prompts import SYSTEM_PROMPT
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient

if TYPE_CHECKING:
    from teacher_assistant.application.services.conversation_service import ConversationService


class AnswerQuestionUseCase:
    """Orchestrates the Q&A flow: builds the message list, calls the LLM, returns a response."""

    def __init__(self, client: OpenAIClient) -> None:
        """Initialise with an OpenAIClient."""
        self._client = client

    def execute(
        self,
        question: StudentQuestion,
        conversation_messages: list[dict] | None = None,
        conversation_service: ConversationService | None = None,
    ) -> TeacherAssistantResponse:
        """Answer a student question and return a structured response.

        When conversation_service is provided it is used for history; otherwise
        falls back to the conversation_messages list.
        """
        if conversation_service is not None:
            conversation_service.add_turn("user", question.content)
            messages = conversation_service.get_messages()
        else:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            if conversation_messages:
                messages.extend(conversation_messages)
            messages.append({"role": "user", "content": question.content})

        answer = self._client.complete(messages)
        tokens_answer = self._client.last_token_count()

        if conversation_service is not None:
            conversation_service.add_turn("assistant", answer)

        confidence_messages = [
            {
                "role": "user",
                "content": (
                    f"Given this question: {question.content}\n"
                    f"And this answer: {answer}\n"
                    "Rate your confidence in the accuracy of the answer "
                    "on a scale of 0.0 to 1.0"
                ),
            }
        ]
        rating = self._client.complete_structured(confidence_messages, ConfidenceRating)
        tokens_confidence = self._client.last_token_count()

        return TeacherAssistantResponse(
            question_id=question.question_id,
            answer=answer,
            confidence=rating.score,
            model_used=self._client._settings.openai_model,
            tokens_used=tokens_answer + tokens_confidence,
            sources_used=[],
        )
