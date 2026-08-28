# Spec: LangSmith Observability

## Overview
Instrument all LLM calls with LangSmith tracing so every
call is visible in the LangSmith dashboard enabling
debugging, performance monitoring, and prompt analysis.

## Behaviour

### LangSmith Configuration
- configure_langsmith(settings: Settings) -> None
  function in infrastructure/monitoring/langsmith_tracer.py
- Sets environment variables required by LangSmith:
  LANGCHAIN_TRACING_V2 = "true"
  LANGCHAIN_API_KEY = settings.langsmith_api_key
  LANGCHAIN_PROJECT = settings.langsmith_project
- If settings.langsmith_api_key is None:
  function returns immediately without setting variables
  no error raised — tracing silently skipped
- configure_langsmith() called once at startup in:
  main.py before CLI loop starts
  main_stream.py before CLI loop starts

### Traced LLM Methods
- @traceable decorator from langsmith applied to:
  OpenAIClient.complete() with name="openai-complete"
  OpenAIClient.stream_complete() with
    name="openai-stream"
  OpenAIClient.complete_structured() with
    name="openai-structured"
- Decorator imported: from langsmith import traceable
- Traces automatically capture:
  input messages
  output content
  model parameters
  token usage

### Trace Verification
- experiments/langsmith_verify.py standalone script
- Calls configure_langsmith() with real settings
- Runs 3 sample questions through AnswerQuestionUseCase
- Prints instructions to verify traces in dashboard:
  "Open https://smith.langchain.com and check project:
  {settings.langsmith_project}"
- Prints list of traced call names to expect

## Implementation Notes
- langsmith @traceable works as standard decorator
- No changes to method signatures required
- Tracing is transparent to callers
- LangSmith captures traces asynchronously —
  application does not wait for trace upload
- If LangSmith API is unreachable tracing fails
  silently — application continues normally

## Constraints
- LangSmith imports restricted to
  infrastructure/monitoring/
- @traceable must only wrap OpenAIClient methods
  not entire use cases
- Application must never crash due to tracing failure

## Out of Scope
- Custom trace metadata or tags
- LangSmith evaluation datasets
- LangSmith feedback collection