# Spec: Conversation Engine

## Overview
Build the conversation memory service maintaining multi-turn
dialogue state, upgrade the CLI chatbot with streaming
responses, and establish a reusable prompt template system.

## Behaviour

### Conversation Domain Models
- ConversationTurn in domain/models.py:
  role: Literal["system", "user", "assistant"]
  content: str
  timestamp: datetime
- ConversationHistory in domain/models.py:
  session_id: str
  turns: list[ConversationTurn] = []
  max_turns: int = 20

### Conversation Service
- ConversationService in
  application/services/conversation_service.py
- ConversationService.__init__(
    session_id: str,
    max_turns: int = 20) -> None
  creates empty ConversationHistory
- ConversationService.add_turn(
    role: Literal["system","user","assistant"],
    content: str) -> None
  appends ConversationTurn with current timestamp
  calls trim_history() after appending
- ConversationService.get_messages() -> list[dict]
  returns turns formatted as OpenAI message dicts:
  [{"role": turn.role, "content": turn.content}]
  system turn always placed first in returned list
- ConversationService.trim_history() -> None
  removes oldest non-system turns when
  len(turns) > max_turns
  system turn is never removed
- ConversationService.clear() -> None
  resets turns to empty list preserving session_id

### Updated Answer Question Use Case
- AnswerQuestionUseCase.execute() updated to:
  accept optional ConversationService parameter
  when provided: pass service.get_messages() as
  conversation_messages to OpenAIClient.complete()
  after response: call service.add_turn() for both
  user question and assistant answer

### Prompt Template System
- PromptTemplate class in domain/prompts.py:
  PromptTemplate.__init__(template: str) -> None
  PromptTemplate.render(**kwargs) -> str
  replaces {key} placeholders with kwargs values
  raises ValueError if required key missing
- Pre-defined templates in domain/prompts.py:
  SUBJECT_AWARE_PROMPT: PromptTemplate
    template includes {subject} placeholder
  GRADE_LEVEL_PROMPT: PromptTemplate
    template includes {grade_level} placeholder
  DETAILED_ANSWER_PROMPT: PromptTemplate
    template includes {detail_level} placeholder

### Streaming CLI Chatbot
- main_stream.py CLI entry point for streaming chatbot
- On startup:
  prints welcome message in rich Panel
  generates session_id as uuid4
  creates ConversationService with session_id
  adds SYSTEM_PROMPT as first system turn
- Main loop:
  prompts user with rich.prompt.Prompt.ask()
  user types "exit" → prints goodbye and exits
  passes input to AnswerQuestionUseCase.execute()
    with ConversationService
  streams response using OpenAIClient.stream_complete()
  prints each token with print(token, end="", flush=True)
  after stream complete: prints newline
  assembled full response added to ConversationService
    as assistant turn
- main.py standard non-streaming CLI chatbot:
  same structure but uses complete() not stream_complete()
  prints full response in rich Panel after completion

## Implementation Notes
- session_id for main.py generated as uuid4 at startup
- trim_history preserves system turn by filtering
  turns where role != "system" for trimming candidates
- PromptTemplate.render() uses str.format(**kwargs)
- stream_complete assembles full string by concatenating
  yielded tokens before adding to ConversationService

## Constraints
- ConversationHistory and ConversationTurn are pure
  domain models with zero external imports
- ConversationService must not call OpenAI directly
- No file persistence of conversation history in Phase 1

## Out of Scope
- Multiple simultaneous conversation sessions
- Conversation export to file
- Session resumption from storage