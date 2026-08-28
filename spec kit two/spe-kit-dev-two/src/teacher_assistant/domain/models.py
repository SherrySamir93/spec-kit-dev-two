"""Domain models for the Teacher Assistant."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class StudentQuestion(BaseModel):
    """A question submitted by a student to the teacher assistant."""

    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    subject: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TeacherAssistantResponse(BaseModel):
    """The teacher assistant's answer to a StudentQuestion."""

    response_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question_id: str
    answer: str
    confidence: float
    sources_used: list[str] = []
    model_used: str
    tokens_used: int
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ConversationTurn(BaseModel):
    """A single utterance in a conversation session."""

    role: Literal["system", "user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationHistory(BaseModel):
    """The full ordered dialogue for one session."""

    session_id: str
    turns: list[ConversationTurn] = []
    max_turns: int = 20


class QuestionClassification(BaseModel):
    """The result of classifying a student question into a pedagogical category."""

    label: Literal["factual", "conceptual", "procedural", "opinion"]
    confidence: float
    reasoning: str


class ConfidenceRating(BaseModel):
    """Internal structured assessment of answer quality; not part of the public contract."""

    score: float
    reasoning: str


class EvaluationResult(BaseModel):
    """A structured record of one evaluated test case."""

    test_case_id: str
    question: str
    expected_answer: str
    actual_answer: str
    passed: bool
    score: float | None = None
    metric_name: str | None = None
    evaluated_at: datetime = Field(default_factory=datetime.utcnow)


class RetrievalResult(BaseModel):
    """A single result from a vector store similarity query."""

    document_id: str
    content: str
    metadata: dict
    distance: float
