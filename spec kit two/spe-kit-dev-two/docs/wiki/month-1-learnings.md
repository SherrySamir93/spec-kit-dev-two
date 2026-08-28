# Month 1 Learnings — Teacher Assistant Phase 1

## Key Concepts Learned

- **Large Language Models (LLMs)**: Text-generation models that predict the most
  probable next tokens given a context window; accessed via an API with a messages
  array of system, user, and assistant turns.
- **Structured outputs**: LLMs can be constrained to return JSON matching a Pydantic
  schema via `beta.chat.completions.parse()`, eliminating manual JSON extraction.
- **Streaming**: LLMs yield tokens incrementally via server-sent events; streaming
  dramatically improves perceived latency for the end user.
- **Prompt engineering**: System prompts set assistant persona and behaviour; few-shot
  examples and role-specific instructions measurably change output quality.
- **Token counting**: Every API call consumes prompt + completion tokens; tracking
  usage enables cost monitoring and context-window management.
- **RAG pattern (local)**: Retrieval-Augmented Generation augments LLM answers with
  retrieved context; Phase 1 used keyword matching as a lightweight substitute for
  semantic search.
- **Evaluation tiers**: Manual heuristic checks (fast, cheap) and automated metric
  suites (slower, calibrated) serve different debugging needs and should both exist.
- **Observability**: Decorating LLM calls with `@traceable` sends structured traces to
  LangSmith, enabling prompt analysis, latency tracking, and regression detection.

---

## Architecture Decisions

| Decision | Rationale | Alternatives Considered |
|---|---|---|
| Clean Architecture with 4 layers | Enforces separation of concerns; domain has zero dependencies; makes LLM provider swappable | Flat script-per-feature; rejected — untestable, hard to extend |
| Pydantic for domain models | Provides runtime validation, free JSON serialisation, and TypeVar bounds for structured output generics | dataclasses; rejected — no built-in validation or `model_dump` |
| pyproject.toml only (no requirements.txt) | Single source of truth for dependencies; pip-installable in editable mode | requirements.txt; rejected — duplicates information and is not PEP 517 |
| pydantic-settings for configuration | Type-validated Settings class with `.env` loading; secrets never hardcoded | python-dotenv alone; rejected — no type coercion or field defaults |
| rich for all CLI output | Consistent, styled terminal UI; enforced via constitution; eliminates bare print() | Click/Typer; not needed — no subcommands required in Phase 1 |
| LangSmith via environment variables | Zero application code change required; `@traceable` activates when env vars present | Explicit SDK calls; rejected — couples observability to business logic |

---

## Tools and Libraries

| Tool | Purpose | Key Methods Used |
|---|---|---|
| openai (v3.x) | LLM API client | `chat.completions.create()`, `beta.chat.completions.parse()`, `stream=True` |
| pydantic v2 | Data validation and structured output schema | `BaseModel`, `Field`, `model_dump(mode="json")` |
| pydantic-settings | Environment-based configuration | `BaseSettings`, `SettingsConfigDict` |
| langsmith | LLM call tracing and observability | `@traceable(name=...)`, environment variable activation |
| deepeval | Automated answer-quality evaluation | `LLMTestCase`, `AnswerRelevancyMetric`, `metric.measure()` |
| rich | CLI output formatting | `Panel`, `Table`, `Prompt.ask()`, `Console`, `border_style` |

---

## Code Patterns Established

- **Dependency injection via constructor**: Every class accepts its collaborators as
  constructor arguments; never instantiated inside the class body. Enables substitution
  without code changes.
- **Domain exception wrapping**: All external service failures caught at the
  infrastructure boundary and re-raised as named domain exceptions
  (`LLMCallError`, `FAQLoadError`, etc.).
- **TypeVar bound to BaseModel**: `T = TypeVar("T", bound=BaseModel)` enables
  `complete_structured()` to return a concretely typed instance without casting.
- **Intermediate token accumulation**: Store `last_token_count()` after each
  sequential LLM call to sum costs when multiple calls occur per user request.
- **Falsy API-key guard**: `if not settings.langsmith_api_key: return` treats both
  `None` and empty string as absent, avoiding silent tracing failures.
- **Set intersection word matching**: `len(set_a & set_b) >= threshold` is O(1) after
  tokenisation and is deterministic — same input, same result every time.

---

## Challenges and Solutions

| Challenge | Solution | Lesson Learned |
|---|---|---|
| openai SDK jumped to v3.x mid-project | Verified `OpenAI`, `chat.completions.create`, and `beta.parse` all present at runtime; API surface unchanged | Always verify SDK surface at runtime, not just version numbers |
| `complete_structured()` not tracking token usage | Added `self._last_usage = response.usage` to the structured call, consistent with `complete()` | Token tracking must be added to every call path, not just the primary one |
| Streaming `print()` vs constitution rule | Used `Console.print(token, end="", highlight=False)` instead of bare `print()` | Constitution constraints sometimes require creative resolution; document the resolution |
| Windows cp1252 encoding with Unicode FAQ content | Opened `faq.json` with `encoding="utf-8"` explicitly | Always specify encoding when reading files containing non-ASCII characters |
| `AnswerQuestionUseCase` importing from infrastructure | Pragmatic Phase 1 decision; domain interface deferred | Note violations explicitly and schedule a refactoring cluster |

---

## Phase 2 Preparation

- **Semantic FAQ matching**: Replace keyword intersection with embedding-based cosine
  similarity using a vector store (e.g., ChromaDB) for dramatically better recall.
- **FaithfulnessMetric**: Add DeepEval's `FaithfulnessMetric` to the evaluation suite
  to measure whether answers are grounded in the FAQ source, not just relevant.
- **Domain interface for LLM client**: Introduce `LLMClientInterface` in
  `domain/interfaces.py` so `AnswerQuestionUseCase` depends on an abstraction, not the
  concrete `OpenAIClient`.
- **Ragas evaluation**: Add Ragas framework metrics (context recall, answer relevancy,
  faithfulness) to the automated evaluation pipeline for multi-dimensional scoring.
- **CI/CD integration**: Run the DeepEval suite on every pull request with a minimum
  pass-rate gate to catch quality regressions automatically.
- **Conversation persistence**: Add an optional storage adapter so conversation history
  survives process restarts, enabling resumable sessions.
