# Implementation Plan: Conversation Engine

**Branch**: `003-conversation-engine` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-conversation-engine/spec.md`

## Summary

Extend the domain layer with `ConversationTurn`, `ConversationHistory`, and
`PromptTemplate`. Add `ConversationService` to the application services layer to manage
in-memory session state with bounded history and system-turn preservation. Update
`AnswerQuestionUseCase` to accept and update a `ConversationService`. Add two CLI entry
points: `main.py` (non-streaming, `rich.Panel` output) and `main_stream.py` (streaming,
incremental token display). No new external dependencies are required.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: pydantic>=2.0.0, rich>=13.0.0, openai>=1.40.0 — all already
in `pyproject.toml`; no additions needed

**Storage**: N/A — conversation history is in-memory only; no persistence in Phase 1

**Testing**: No tests requested in this feature

**Target Platform**: Local CLI; requires live OpenAI API access for the two entry points

**Project Type**: CLI application; two entry points sharing the same application layer

**Performance Goals**: First streaming token displayed within 3 seconds of user input

**Constraints**:
- `ConversationTurn` and `ConversationHistory` MUST have zero third-party imports
  (stdlib and existing Pydantic foundation are acceptable for consistency)
- `ConversationService` MUST NOT call OpenAI or import from infrastructure
- No file persistence of conversation history in Phase 1
- Streaming token display MUST use `rich.Console` — bare `print()` is forbidden
- Single session only; no concurrent session support

**Scale/Scope**: Single-developer Phase 1; single active session per run; in-memory
state only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `ConversationService` → application/services/; domain models → domain/; `main.py` / `main_stream.py` are composition roots that wire all dependencies |
| II. Language and Type Safety | ✅ PASS | `Literal["system","user","assistant"]` for role; full type annotations; docstrings on all classes and public methods |
| III. Dependency & Config Management | ✅ PASS | No new dependencies; `Settings` injected into CLI entry points |
| IV. Code Quality and Isolation | ✅ PASS | `ConversationService` imports only from domain; CLI entry points perform all wiring; no OpenAI imports outside infrastructure |
| V. CLI and Observability | ⚠️ TENSION | Streaming token display: spec says `print(token, end="", flush=True)`; constitution forbids bare `print()`. **Resolution**: use `Console().print(token, end="", highlight=False)` — satisfies "use rich" rule. LangSmith tracing deferred to monitoring cluster. |

**Complexity Tracking** (constitution tension only):

| Item | Resolution |
|---|---|
| Streaming bare `print()` in spec | Replace with `rich.Console.print(token, end="", highlight=False)` — same output, constitution-compliant |

## Project Structure

### Documentation (this feature)

```text
specs/003-conversation-engine/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── conversation-api.md  ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
src/teacher_assistant/
├── domain/
│   ├── models.py                              (MODIFIED: + ConversationTurn, ConversationHistory)
│   └── prompts.py                             (MODIFIED: + PromptTemplate class + 3 templates)
├── application/
│   ├── use_cases/
│   │   └── answer_question.py                 (MODIFIED: accept optional ConversationService)
│   └── services/
│       └── conversation_service.py            (NEW)
├── main.py                                    (NEW: non-streaming CLI chatbot)
└── main_stream.py                             (NEW: streaming CLI chatbot)
```

**Structure Decision**: All new files slot directly into the existing
constitution-prescribed hierarchy. Two composition-root entry points (`main.py`,
`main_stream.py`) are both permitted — the constitution's "sole composition root" rule
applies to wiring logic, not to limiting the count of runnable entry points.
