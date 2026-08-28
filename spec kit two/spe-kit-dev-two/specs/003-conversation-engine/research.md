# Research: Conversation Engine

**Feature**: 003-conversation-engine
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: PromptTemplate Placeholder Substitution

**Decision**: Implement `render(**kwargs)` using `str.format_map(kwargs)`. Catch
`KeyError` and re-raise as `ValueError` with the missing key name in the message.

**Rationale**: `str.format_map` accepts a mapping directly and raises `KeyError` for
any `{placeholder}` that has no corresponding key. Wrapping this in a `try/except
KeyError` and converting to `ValueError` gives the caller a clear, stdlib-standard
error type. The spec says "raises ValueError if required key missing" — this satisfies
that contract exactly. Extra kwargs beyond what the template references are silently
ignored by `str.format_map`.

**Alternatives considered**:
- `str.format(**kwargs)`: identical behaviour but `format_map` is more idiomatic when
  passing a mapping; either would work
- Regex-based substitution: unnecessary complexity; `str.format_map` handles all cases
- `string.Template` ($ syntax): different placeholder syntax from the specified
  `{key}` format

---

## Decision 2: Trim History Strategy

**Decision**: In `trim_history()`, separate turns into system turns and non-system
turns. When `len(turns) > max_turns`, keep all system turns and take only the most
recent non-system turns to fill the remaining capacity
(`non_system[-remaining:]`). Reassemble as `system_turns + kept_non_system`.

**Rationale**: System turns carry the assistant persona and MUST never be removed.
Keeping only the most recent non-system turns preserves the most relevant context
window. The algorithm is O(n) and requires no sorting since turns are already
in insertion order.

**Alternatives considered**:
- Remove the oldest turn unconditionally: risks removing the system prompt
- Rolling deque with `maxlen`: convenient but doesn't preserve the system-first
  invariant without a custom wrapper

---

## Decision 3: Streaming Token Display

**Decision**: Use `rich.Console().print(token, end="", highlight=False)` for each
yielded token, followed by `console.print()` (newline) after the stream ends.

**Rationale**: The spec says `print(token, end="", flush=True)` but the constitution
forbids bare `print()`. `Console.print` with `end=""` and `highlight=False` (to
prevent rich syntax highlighting from corrupting partial tokens) provides identical
terminal behaviour while staying within the rich contract. A single `Console` instance
is created at startup and reused throughout the session.

**Alternatives considered**:
- `sys.stdout.write(token)`: bypasses rich entirely; violates constitution
- `rich.Live`: powerful for updating a live region but adds complexity; overkill for
  a simple sequential stream where tokens just append

---

## Decision 4: ConversationService get_messages() System-Turn Ordering

**Decision**: `get_messages()` returns all turns in their stored order. The system
turn is always first because it is the first turn added at session startup (via
`add_turn("system", SYSTEM_PROMPT)` in the CLI entry points), and `trim_history()`
always preserves system turns at the front.

**Rationale**: Relying on insertion order (which is preserved and never violated by
trimming) is simpler than sorting or re-ordering at retrieval time. The spec says
"system turn always placed first in returned list" — this is guaranteed by the
add/trim invariant rather than sorting logic in `get_messages()`.

**Alternatives considered**:
- Re-sort by role priority in `get_messages()`: adds complexity; the invariant is
  better enforced at write time (add + trim) than at read time

---

## Decision 5: Updated AnswerQuestionUseCase Signature

**Decision**: Add an optional `conversation_service: ConversationService | None = None`
parameter to `execute()`. When provided: call `service.add_turn("user", ...)` before
the LLM call, use `service.get_messages()` as the message list, and call
`service.add_turn("assistant", answer)` after. When `None`: fall back to the existing
`conversation_messages` parameter path unchanged.

**Rationale**: Making the parameter optional preserves backward compatibility with
existing callers (experiment scripts, cluster 002 tests) that pass `None`. The
service handles history state; the use case only reads and writes to it — no
business logic leaks into the service.

**Alternatives considered**:
- Replace `conversation_messages: list[dict]` entirely: breaks backward compatibility
- Pass both independently: caller would have to manage state and message list
  separately, defeating the purpose of the service

---

## Decision 6: Streaming CLI Architecture

**Decision**: `main_stream.py` manages the streaming loop directly, bypassing
`AnswerQuestionUseCase`. It adds the user turn to `ConversationService`, calls
`client.stream_complete(service.get_messages())`, assembles the full response by
joining yielded tokens, then adds the assistant turn to the service.

**Rationale**: `AnswerQuestionUseCase.execute()` calls `complete()` (non-streaming)
internally — it cannot be used for streaming without adding a second API call and
discarding the response. Driving the loop from the CLI entry point keeps the use case
single-responsibility and avoids a wasteful double-call. The trade-off is that the
conversation-history update logic is duplicated between the use case and the CLI; this
is acceptable for Phase 1.

**Alternatives considered**:
- Add a `stream=True` flag to the use case: couples streaming I/O concerns into the
  application layer, violating separation of concerns
- Call `execute()` then `stream_complete()` sequentially: two API calls per turn —
  expensive and produces two LLM responses

---

## Decision 7: Literal Type for ConversationTurn.role

**Decision**: Use `typing.Literal["system", "user", "assistant"]` for the `role`
field. This is stdlib — no third-party import needed.

**Rationale**: `Literal` constrains the field to the three valid OpenAI message roles
at type-check time. Pydantic validates `Literal` fields at runtime, raising a
`ValidationError` for any invalid role value. Zero additional dependencies.

**Alternatives considered**:
- `str` with runtime validation: loses static type safety
- `enum.Enum`: valid but verbose for three string constants; `Literal` is more concise
