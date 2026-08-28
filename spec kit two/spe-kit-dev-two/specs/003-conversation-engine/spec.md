# Feature Specification: Conversation Engine

**Feature Branch**: `003-conversation-engine`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Build the conversation memory service maintaining multi-turn
dialogue state, upgrade the CLI chatbot with streaming responses, and establish a reusable
prompt template system."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Conversation Context Is Preserved Across Multiple Turns (Priority: P1)

A student asks a series of related questions in one session. The assistant remembers what
was said earlier in the conversation and produces answers that reflect that context. The
history is bounded so that very long conversations do not grow without limit.

**Why this priority**: Without memory, every question is answered in isolation — the
assistant cannot support follow-up questions, corrections, or topic continuity. This is
the foundational capability that distinguishes a chatbot from a single-shot Q&A tool.

**Independent Test**: Can be fully tested by adding several turns to a conversation
service instance, calling `get_messages()`, and asserting the returned list matches the
expected order and content — no network access required.

**Acceptance Scenarios**:

1. **Given** a conversation with prior turns, **When** the Q&A use case executes with
   that conversation, **Then** the message list sent to the assistant includes the prior
   exchange.
2. **Given** a conversation at maximum capacity, **When** a new turn is added, **Then**
   the oldest non-system turns are removed and the system turn is always preserved.
3. **Given** a conversation with turns, **When** `clear()` is called, **Then** all turns
   are removed and a fresh message list can begin.

---

### User Story 2 - User Experiences a Streaming Chat Interface (Priority: P2)

A student types a question in the CLI and sees the assistant's answer appear word by word
in real time rather than waiting for the full response. The conversation history is
maintained between questions in the same session.

**Why this priority**: Streaming dramatically improves perceived responsiveness. It
enables the student to start reading before the answer is fully generated and to
interrupt if the response is going in the wrong direction.

**Independent Test**: Can be fully tested by running the streaming CLI entry point,
entering one question, and confirming that text appears incrementally and that the
session persists across a second question.

**Acceptance Scenarios**:

1. **Given** the streaming CLI is running, **When** the student types a question,
   **Then** response text appears incrementally in the terminal without waiting for
   the full response to complete.
2. **Given** the student has asked one question, **When** they ask a follow-up,
   **Then** the assistant's answer reflects the prior exchange in the same session.
3. **Given** the student types `exit`, **When** the CLI loop processes the input,
   **Then** the programme exits cleanly with a goodbye message.

---

### User Story 3 - Developer Composes Reusable Prompt Variants (Priority: P3)

A developer needs to generate prompt text from a named template by supplying variable
values at call time. Missing required variables are reported immediately as a clear
error, not silently swallowed.

**Why this priority**: A template system decouples prompt content from application
logic, enabling prompt variants (subject-aware, grade-level-specific, detail-level
variants) to be composed and reused without duplicating string construction.

**Independent Test**: Can be fully tested by rendering each pre-defined template with
valid kwargs and asserting the placeholders are replaced, then attempting to render
with a missing kwarg and asserting an error is raised — no network access required.

**Acceptance Scenarios**:

1. **Given** a template with a placeholder, **When** rendered with the required
   keyword argument, **Then** the returned string contains the supplied value in place
   of the placeholder.
2. **Given** a template with a placeholder, **When** rendered without the required
   keyword argument, **Then** a clear error is raised identifying the missing variable.
3. **Given** the three pre-defined templates (subject-aware, grade-level,
   detail-level), **When** each is rendered with its required variable, **Then** all
   three return non-empty strings with the placeholder replaced.

---

### Edge Cases

- What happens when the conversation history reaches exactly `max_turns`? → The next
  `add_turn()` call MUST trim the oldest non-system turn before appending the new one,
  keeping total turns at `max_turns`.
- What happens if the student types an empty string at the CLI prompt? → The system
  MUST silently skip empty input and prompt again rather than sending a blank message
  to the LLM.
- What happens when a template is rendered with extra keyword arguments beyond those
  required? → Extra kwargs MUST be silently ignored; only missing required ones raise
  an error.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST maintain an ordered list of conversation turns across
  multiple Q&A cycles within a session, including role and content for each turn.
- **FR-002**: The conversation history MUST cap at a configurable maximum number of
  turns; when exceeded, the oldest non-system turns MUST be removed first.
- **FR-003**: The system turn MUST always appear first in the message list returned to
  the LLM and MUST never be removed by the trimming mechanism.
- **FR-004**: The Q&A use case MUST update the conversation history with both the user
  question and the assistant answer when a conversation service is provided.
- **FR-005**: A streaming CLI entry point MUST display answer text incrementally as it
  is produced, one token at a time.
- **FR-006**: Both CLI entry points MUST maintain conversation context within a session
  and exit cleanly when the user types `exit`.
- **FR-007**: A prompt template MUST replace named placeholders with caller-supplied
  values and raise an error when a required placeholder value is absent.
- **FR-008**: At least three pre-defined prompt templates MUST be available covering
  subject-aware, grade-level, and detail-level response variants.

### Key Entities

- **ConversationTurn**: A single utterance in a conversation — carries a role
  (system, user, or assistant), content text, and a creation timestamp.
- **ConversationHistory**: The full dialogue for a session — carries a session
  identifier, an ordered list of turns, and a maximum turn count.
- **PromptTemplate**: A reusable prompt pattern — carries a template string with
  named placeholders and a render method that substitutes caller-supplied values.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A conversation history correctly reflects all turns added within a
  session, in insertion order, when retrieved.
- **SC-002**: Adding a turn to a history at maximum capacity results in a history
  whose length equals `max_turns`, not `max_turns + 1`.
- **SC-003**: The streaming CLI displays the first token of a response within 3
  seconds of the user pressing Enter on a standard internet connection.
- **SC-004**: 100% of prompt template render calls with a missing required placeholder
  raise an error — no silent blank substitutions.
- **SC-005**: All three pre-defined templates render without error when supplied with
  their documented required variables.

## Assumptions

- Conversation history is held in memory only; no persistence to storage in Phase 1.
- A single session is active at a time; concurrent sessions are out of scope.
- The streaming CLI assembles the full streamed response into a string before adding
  it to the conversation history as an assistant turn.
- The standard (non-streaming) CLI entry point (`main.py`) follows the same session
  and history management pattern as the streaming entry point.
- Empty input from the user is silently skipped rather than rejected with an error.
