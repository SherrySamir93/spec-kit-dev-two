# Research: LLM Core

**Feature**: 002-llm-core
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: openai SDK v1.40+ Structured Output API

**Decision**: Use `client.beta.chat.completions.parse()` for structured outputs,
passing `response_format=ResponseModel` and reading
`response.choices[0].message.parsed`.

**Rationale**: The `beta.parse()` method, available from openai SDK v1.40+, handles
all JSON schema generation from a Pydantic model and deserialises the response into a
typed instance automatically. It avoids manual JSON extraction and schema-building.
The return value is a fully populated Pydantic model instance ready for field access.

**Alternatives considered**:
- Manual `response_format={"type": "json_object"}` + `model.model_validate(json.loads(...))`:
  works but requires error-prone manual schema description and JSON parsing
- `instructor` library: third-party wrapper; adds a dependency not approved by the
  constitution's technology-stack principle

---

## Decision 2: TypeVar Pattern for complete_structured

**Decision**: Declare `T = TypeVar("T", bound=BaseModel)` at module level in
`openai_client.py`. Method signature:
`def complete_structured(self, messages: list[dict], response_model: type[T]) -> T`.

**Rationale**: Binding `T` to `BaseModel` constrains callers to pass only Pydantic
models as `response_model`, which is the only type the SDK accepts. The `type[T]`
annotation makes the return type concrete — the static type checker infers the exact
model class rather than returning `BaseModel`.

**Alternatives considered**:
- Unbound `TypeVar`: loses type inference at the call site; callers must cast
- `Generic[T]` on the class level: unnecessary complexity for a single generic method

---

## Decision 3: Iterator Return Type for stream_complete

**Decision**: Annotate `stream_complete` as `-> Iterator[str]` using
`from collections.abc import Iterator`. Implement as a generator function
(using `yield`).

**Rationale**: `collections.abc.Iterator` is the correct runtime-checkable ABC for
lazy sequences. Using a generator body with `yield` avoids buffering the full stream
in memory. The `if chunk.choices[0].delta.content is not None` guard satisfies the
edge-case requirement to skip empty delta chunks.

**Alternatives considered**:
- `Generator[str, None, None]`: more precise but verbose and unnecessary for callers
- `Iterable[str]`: broader type; `Iterator` is the correct narrower interface

---

## Decision 4: Domain Model ID and Timestamp Generation

**Decision**: Use `str(uuid.uuid4())` for IDs and `datetime.utcnow()` for timestamps.
Both values are computed inside `default_factory` via `field(default_factory=...)`.

**Rationale**: `uuid4` provides random, collision-resistant identifiers with no external
dependency. `datetime.utcnow()` produces a consistent, sortable UTC timestamp. Both
are stdlib — no new imports. Timezone-aware datetimes are deferred to a later cluster.

**Alternatives considered**:
- `uuid1()`: encodes MAC address — privacy concern, unnecessary for Phase 1
- `datetime.now(tz=timezone.utc)`: timezone-aware; deferred per spec constraints

---

## Decision 5: Pydantic vs Dataclass for Domain Models

**Decision**: Use Pydantic `BaseModel` for `StudentQuestion` and
`TeacherAssistantResponse`.

**Rationale**: `complete_structured` requires the response model to be a Pydantic
`BaseModel` subclass. Using Pydantic for all domain models provides consistency,
built-in validation, and serialisation without extra dependencies. The `field`
and `default_factory` patterns work identically to `dataclasses`.

**Alternatives considered**:
- `dataclasses.dataclass`: no validation; incompatible with `complete_structured`
  which expects `BaseModel` subclasses

---

## Decision 6: Token Usage Storage

**Decision**: Store `response.usage` in `self._last_usage: CompletionUsage | None`
after each `complete()` call. `last_token_count()` returns
`self._last_usage.total_tokens if self._last_usage else 0`.

**Rationale**: Holding the last usage object as instance state avoids returning it
from `complete()` (which would change the return type). The sentinel `None` default
satisfies the SC-005 requirement that the count is zero before any call is made.
`stream_complete` does not update `_last_usage` per the spec constraint.

**Alternatives considered**:
- Return `(str, int)` tuple from `complete()`: breaks the clean single-return contract
- Separate `UsageTracker` service: over-engineered for Phase 1

---

## Decision 7: Experiment Script Structure

**Decision**: `experiments/parameter_comparison.py` is a self-contained standalone
script. It imports `Settings`, `OpenAIClient`, and `rich.table.Table` directly,
instantiates them, and runs the sweeps. No dependency on `AnswerQuestionUseCase` —
it calls `OpenAIClient.complete()` directly to keep parameter control explicit.

**Rationale**: Experiment scripts are intentionally outside the application
architecture — they are investigative tools. Calling the client directly avoids
routing through the use case which has fixed parameter defaults. This matches the
spec's intent of "parameter experimentation capability".

**Alternatives considered**:
- Calling `AnswerQuestionUseCase.execute()` with overrides: use case signature does not
  expose per-call overrides; direct client use is cleaner for experiments
