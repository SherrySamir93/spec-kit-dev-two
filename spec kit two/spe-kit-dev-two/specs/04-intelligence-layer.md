# Spec: Intelligence Layer

## Overview
Build the question classification use case using structured
outputs, upgrade the TeacherAssistantResponse with dynamic
confidence scoring, and establish the full structured output
pattern using Pydantic models throughout.

## Behaviour

### Question Classification Model
- QuestionClassification in domain/models.py:
  label: Literal["factual","conceptual",
    "procedural","opinion"]
  confidence: float — 0.0 to 1.0
  reasoning: str — brief explanation of classification

### Classify Question Use Case
- ClassifyQuestionUseCase in
  application/use_cases/classify_question.py
- ClassifyQuestionUseCase.__init__(
    client: OpenAIClient) -> None
- ClassifyQuestionUseCase.execute(
    question: StudentQuestion) -> QuestionClassification
  builds messages with CLASSIFICATION_PROMPT as system
  and question.content as user message
  calls OpenAIClient.complete_structured(messages,
    QuestionClassification)
  returns parsed QuestionClassification instance
- Category definitions for CLASSIFICATION_PROMPT:
  factual: questions with one correct answer based on facts
  conceptual: questions about understanding ideas or
    principles
  procedural: questions about how to do something
    step by step
  opinion: questions asking for a perspective or
    recommendation

### Confidence Rating Model
- ConfidenceRating in domain/models.py:
  score: float — 0.0 to 1.0
  reasoning: str — why this confidence level

### Dynamic Confidence in Answer Use Case
- AnswerQuestionUseCase.execute() upgraded:
  after generating answer: makes second LLM call
  using complete_structured() with ConfidenceRating
  confidence prompt provides original question and
  generated answer asking LLM to rate confidence
  TeacherAssistantResponse.confidence populated from
  ConfidenceRating.score
  TeacherAssistantResponse.tokens_used updated to
  include both calls combined token count

### Structured Response Model Completion
- TeacherAssistantResponse fully populated:
  confidence: from ConfidenceRating.score (dynamic)
  model_used: from Settings.openai_model
  tokens_used: total from both LLM calls
  sources_used: empty list (populated in Phase 2)
  all fields populated — no hardcoded placeholders

### Classifier Experiment Script
- experiments/classifier_test.py standalone script
- Defines 5 sample student questions covering
  different subjects and question types
- Runs each through ClassifyQuestionUseCase
- Prints rich Table: Question, Label, Confidence,
  Reasoning Preview

## Implementation Notes
- complete_structured uses openai beta parse method
- ConfidenceRating prompt:
  "Given this question: {question}
  And this answer: {answer}
  Rate your confidence in the accuracy of the answer
  on a scale of 0.0 to 1.0"
- Token count for two calls: sum both
  last_token_count() calls storing intermediate count
- QuestionClassification uses Literal type for label
  ensuring only valid values returned

## Constraints
- Classification must use complete_structured()
  not complete() with manual JSON parsing
- ConfidenceRating call must not be exposed outside
  AnswerQuestionUseCase
- Confidence prompt must include both question and answer
  for accurate self-assessment

## Out of Scope
- Routing based on classification result
  (implemented in Phase 3)
- Multi-label classification
- Classification caching