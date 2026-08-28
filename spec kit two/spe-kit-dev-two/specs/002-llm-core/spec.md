# Feature Specification: LLM Core

**Feature Branch**: `002-llm-core`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Build the OpenAI infrastructure client supporting standard
completion, streaming, and structured Pydantic outputs. Build the core Q&A use case with
system prompt and parameter experimentation capability."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Student Receives an Answer to a Question (Priority: P1)

A student submits a question to the teacher assistant. The assistant returns a coherent,
educationally framed answer along with metadata (confidence level, model used, tokens
consumed). The caller can optionally supply prior conversation messages to maintain context
across multiple turns.

**Why this priority**: This is the core value proposition of the entire system. No other
feature is meaningful without a working Q&A loop.

**Independent Test**: Can be fully tested by submitting a sample question through the use
case (with a live or stubbed API key) and asserting the response carries a non-empty
answer and valid metadata — delivers a functional end-to-end Q&A path.

**Acceptance Scenarios**:

1. **Given** a valid student question and a configured API key, **When** the use case
   executes, **Then** the response contains a non-empty answer, a confidence value
   between 0.0 and 1.0, and the model and token fields are populated.
2. **Given** a student question and a list of prior conversation messages, **When** the
   use case executes, **Then** the answer reflects the provided conversation context.
3. **Given** an LLM API failure, **When** the use case executes, **Then** a named
   LLM-specific error is raised rather than an untyped exception.

---

### User Story 2 - Developer Compares Model Parameter Effects (Priority: P2)

A developer runs a standalone experiment script that submits the same question using
several different temperature values and maximum response lengths, then displays all
results as a formatted comparison table. No source files are modified between runs.

**Why this priority**: Parameter tuning is foundational to optimising response quality.
Providing a runnable experiment tool enables rapid iteration before any production feature
is built.

**Independent Test**: Can be fully tested by executing the experiment script and verifying
a table of results is printed — demonstrates the full parameter sweep without requiring
any application wiring.

**Acceptance Scenarios**:

1. **Given** a running experiment script with a valid API key, **When** executed,
   **Then** a formatted table appears containing at least one row per parameter value
   tested across temperature and maximum-length settings.
2. **Given** a result row in the table, **When** inspected, **Then** it shows the
   parameter name, the value used, and a preview of the response text.

---

### User Story 3 - Application Receives a Schema-Validated Response (Priority: P3)

A calling component submits a question and requests the response in a specific structured
format. The system returns an object whose fields can be accessed by name, with no string
parsing required on the caller's side.

**Why this priority**: Structured outputs enable downstream components (evaluation,
routing, display) to consume LLM results reliably without fragile text extraction.

**Independent Test**: Can be fully tested by requesting a structured response with a known
schema and asserting field access succeeds — demonstrates typed output without parsing.

**Acceptance Scenarios**:

1. **Given** a question and a caller-supplied output schema, **When** the structured
   completion is requested, **Then** the returned object's fields are directly accessible
   by name.
2. **Given** a structured completion request that the LLM cannot satisfy, **When** the
   call fails, **Then** a named LLM-specific error is raised.

---

### Edge Cases

- What happens when the LLM API returns an error on any call type? → A named,
  LLM-specific error MUST be raised in all three completion modes (standard, streaming,
  structured).
- What happens when a streaming response yields a chunk with no text content? → Those
  chunks MUST be silently skipped; the caller receives only non-empty fragments.
- What happens when a per-call parameter override is not supplied? → The system MUST fall
  back to the configured default values transparently.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST accept a student question and return a coherent educational
  answer via the Q&A use case.
- **FR-002**: The system MUST support passing prior conversation messages so answers can
  reflect multi-turn context.
- **FR-003**: The system MUST allow callers to override default model parameters
  (sampling temperature, maximum response length, nucleus-sampling probability) on a
  per-call basis; unset overrides MUST fall back to configured defaults.
- **FR-004**: The system MUST record token usage after each standard completion call and
  expose the total as a retrievable count.
- **FR-005**: The system MUST support streaming responses, yielding partial answer text
  incrementally as it is produced.
- **FR-006**: The system MUST support returning LLM output validated against a
  caller-supplied schema, accessible by field name without string parsing.
- **FR-007**: A developer MUST be able to execute a standalone parameter experiment that
  runs the same question across multiple temperature and maximum-length values and
  displays results in a formatted table.
- **FR-008**: Every response MUST carry a reference to the originating question via a
  shared identifier, and both entities MUST carry a creation timestamp.
- **FR-009**: All LLM API failures MUST be surfaced as a named LLM-specific error type,
  regardless of the completion mode used.

### Key Entities

- **StudentQuestion**: A question submitted by a student — carries a unique identifier,
  question content, an optional subject, and a creation timestamp.
- **TeacherAssistantResponse**: The assistant's reply — carries a unique identifier, a
  reference to the originating question, answer text, a confidence level (0.0–1.0), a
  list of sources (empty in Phase 1), model name, token count, and a creation timestamp.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A student question submitted through the Q&A use case produces a non-empty
  answer within 30 seconds on a standard internet connection.
- **SC-002**: 100% of LLM API failures across all three completion modes are surfaced as
  the named LLM error type — no untyped exceptions escape the LLM layer.
- **SC-003**: The parameter comparison experiment produces a complete result table without
  any modification to application source files.
- **SC-004**: A structured response object's fields are accessible by name in one step,
  with no string parsing required by the caller.
- **SC-005**: Token usage is available for retrieval immediately after every standard
  completion call; the value is zero before the first call is made.

## Assumptions

- A valid OpenAI API key is present in the runtime environment; the experiment script and
  Q&A use case both require live API access to function.
- Confidence scores are fixed at a placeholder value (0.8) in Phase 1; dynamic confidence
  scoring is deferred to a later cluster.
- Sources used are an empty list in Phase 1; retrieval-augmented generation is out of
  scope for this feature.
- Streaming responses do not contribute to token usage tracking in Phase 1.
- Question classification prompt constants are defined as supporting infrastructure for
  future use; no classification use case is executed in this feature.
