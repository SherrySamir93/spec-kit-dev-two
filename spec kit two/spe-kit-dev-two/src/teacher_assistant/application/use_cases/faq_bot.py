"""FAQ Bot use case — local keyword lookup with LLM fallback."""

import json
import string
from pathlib import Path

from teacher_assistant.application.use_cases.answer_question import AnswerQuestionUseCase
from teacher_assistant.domain.exceptions import FAQLoadError
from teacher_assistant.domain.models import StudentQuestion, TeacherAssistantResponse
from teacher_assistant.infrastructure.llm.openai_client import OpenAIClient


def _tokenise(text: str) -> set[str]:
    """Return lowercase word tokens with punctuation stripped."""
    clean = text.lower().translate(str.maketrans("", "", string.punctuation))
    return set(clean.split())


class FAQBotUseCase:
    """Answers questions from the local FAQ database, falling back to the LLM when unmatched."""

    def __init__(self, client: OpenAIClient, faq_path: str = "data/faq.json") -> None:
        """Load FAQ entries from disk and initialise the LLM fallback use case."""
        try:
            raw = Path(faq_path).read_text(encoding="utf-8")
            self._faq: list[dict] = json.loads(raw)
        except FileNotFoundError as exc:
            raise FAQLoadError(f"FAQ file not found: {faq_path}") from exc
        except json.JSONDecodeError as exc:
            raise FAQLoadError(f"FAQ file is not valid JSON: {exc}") from exc
        self._use_case = AnswerQuestionUseCase(client)

    def find_faq_match(self, question: str) -> str | None:
        """Return the FAQ answer for the first entry sharing ≥3 tokens, or None."""
        q_tokens = _tokenise(question)
        for entry in self._faq:
            faq_tokens = _tokenise(entry["question"])
            if len(q_tokens & faq_tokens) >= 3:
                return entry["answer"]
        return None

    def execute(self, question: StudentQuestion) -> TeacherAssistantResponse:
        """Return a FAQ answer when matched, otherwise delegate to the LLM use case."""
        match = self.find_faq_match(question.content)
        if match is not None:
            return TeacherAssistantResponse(
                question_id=question.question_id,
                answer=match,
                confidence=1.0,
                tokens_used=0,
                sources_used=["faq_database"],
                model_used="faq_local",
            )
        response = self._use_case.execute(question)
        response.sources_used = ["llm"]
        return response
