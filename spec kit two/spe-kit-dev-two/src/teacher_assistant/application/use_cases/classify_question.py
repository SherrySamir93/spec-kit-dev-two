"""Use case: classify a student question into a pedagogical category."""

from teacher_assistant.domain.models import QuestionClassification, StudentQuestion
from teacher_assistant.domain.prompts import CLASSIFICATION_PROMPT
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient


class ClassifyQuestionUseCase:
    """Classifies a student question using a structured output call."""

    def __init__(self, client: OpenAIClient) -> None:
        """Initialise with an OpenAIClient."""
        self._client = client

    def execute(self, question: StudentQuestion) -> QuestionClassification:
        """Return a classification for the given question.

        Uses CLASSIFICATION_PROMPT as the system message and the question content
        as the user message. Calls complete_structured() — never complete().
        """
        messages = [
            {"role": "system", "content": CLASSIFICATION_PROMPT},
            {"role": "user", "content": question.content},
        ]
        return self._client.complete_structured(messages, QuestionClassification)
