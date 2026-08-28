# Spec: LLM Core

## Overview
Build the OpenAI infrastructure client supporting standard
completion, streaming, and structured Pydantic outputs.
Build the core Q&A use case with system prompt and
parameter experimentation capability.

## Behaviour

### OpenAI Client
- OpenAIClient class in infrastructure/llm/openai_client.py
- OpenAIClient.__init__(settings: Settings) -> None
  initializes openai.OpenAI(api_key=settings.openai_api_key)
  stores settings as self._settings
- OpenAIClient.complete(
    messages: list[dict],
    temperature: float | None = None,
    max_tokens: int | None = None,
    top_p: float | None = None) -> str
  calls chat.completions.create()
  uses settings values as defaults
  parameter overrides take precedence when provided
  returns response.choices[0].message.content
  stores usage in self._last_usage for token tracking
- OpenAIClient.stream_complete(
    messages: list[dict],
    temperature: float | None = None) -> Iterator[str]
  calls chat.completions.create(stream=True)
  yields each chunk.choices[0].delta.content if not None
- OpenAIClient.complete_structured(
    messages: list[dict],
    response_model: type[T]) -> T
  calls client.beta.chat.completions.parse()
  passes response_format=response_model
  returns response.choices[0].message.parsed
- OpenAIClient.last_token_count() -> int
  returns total_tokens from self._last_usage
  returns 0 if no usage recorded yet
- T = TypeVar("T", bound=BaseModel) at module level
- All three methods catch openai.APIError
  re-raise as LLMCallError preserving original message

### Domain Models
- StudentQuestion in domain/models.py:
  question_id: str — uuid4 generated
  content: str — the question text
  subject: str | None = None
  created_at: datetime — utcnow at creation
- TeacherAssistantResponse in domain/models.py:
  response_id: str — uuid4 generated
  question_id: str — links to StudentQuestion
  answer: str — LLM answer text
  confidence: float — 0.0 to 1.0
  sources_used: list[str] = [] — empty in Phase 1
  model_used: str
  tokens_used: int
  created_at: datetime

### System Prompt
- SYSTEM_PROMPT constant in domain/prompts.py:
  "You are a helpful teacher assistant. Your role is to
  provide clear, accurate, and educational answers to
  student questions. Always explain concepts in a way
  that is appropriate for the student's level. Be
  encouraging and supportive in your responses."
- CLASSIFICATION_PROMPT constant in domain/prompts.py
  explaining the four question categories:
  factual, conceptual, procedural, opinion

### Answer Question Use Case
- AnswerQuestionUseCase in
  application/use_cases/answer_question.py
- AnswerQuestionUseCase.__init__(
    client: OpenAIClient) -> None
- AnswerQuestionUseCase.execute(
    question: StudentQuestion,
    conversation_messages: list[dict] | None = None
    ) -> TeacherAssistantResponse
  builds message list: system prompt + conversation
  history (if provided) + user question
  calls OpenAIClient.complete()
  populates TeacherAssistantResponse with:
    answer from complete()
    confidence hardcoded 0.8 (dynamic in cluster 04)
    model_used from settings
    tokens_used from last_token_count()
    sources_used as empty list

### Parameter Experimentation Script
- experiments/parameter_comparison.py standalone script
- Defines one test question about a school subject
- Runs same question with temperatures: 0.1, 0.7, 1.4
- Runs same question with max_tokens: 50, 200, 500
- Results printed as rich Table:
  Parameter, Value, Response Preview (first 100 chars)

## Implementation Notes
- OpenAI SDK v1.40+ required for beta.parse()
- self._last_usage set from response.usage after complete()
- stream_complete does not update self._last_usage
- uuid.uuid4() used for all ID generation
- datetime.utcnow() used for all timestamps
- Only openai module imported in openai_client.py

## Constraints
- OpenAI imports restricted to infrastructure/llm/ only
- No prompt construction inside OpenAIClient
- No business logic inside OpenAIClient
- AnswerQuestionUseCase must not import openai directly

## Out of Scope
- Retry logic on API failures
- Cost tracking beyond token counting
- Async OpenAI client