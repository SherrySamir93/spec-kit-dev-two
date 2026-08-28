# Feature Specification: FAQ Bot and Documentation

**Feature Branch**: `007-faq-bot`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Build the Phase 1 capstone FAQ Bot that integrates all
prior components: structured outputs, conversation history, RAG-like local FAQ lookup,
and LLM fallback. Document all Month 1 learnings in a personal wiki."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Student Gets an Instant Answer From the FAQ Database (Priority: P1)

A student types a question that closely matches one already in the local FAQ database.
The system responds instantly with the stored answer, indicating the source is the local
database, without making any external API call. The answer carries full confidence and
zero token cost.

**Why this priority**: Local FAQ lookup delivers deterministic, zero-cost, zero-latency
answers for known questions. It is the primary value differentiator of the FAQ Bot over
the plain LLM chatbot.

**Independent Test**: Can be fully tested offline by loading a FAQ file, calling the
match function with a question that shares three or more words with a FAQ entry, and
asserting the FAQ answer is returned — no API access required.

**Acceptance Scenarios**:

1. **Given** a question that shares three or more words with a FAQ entry, **When** the
   FAQ Bot executes, **Then** the response answer matches the FAQ entry, confidence is
   1.0, token count is 0, and the source is identified as the local database.
2. **Given** a question that shares fewer than three words with any FAQ entry, **When**
   the FAQ Bot executes, **Then** the LLM is called and the response identifies the
   source as AI-generated.
3. **Given** a FAQ database with at least ten entries, **When** the bot starts, **Then**
   the number of loaded FAQ entries is displayed in the welcome message.

---

### User Story 2 - Student Gets an AI Answer When No FAQ Match Exists (Priority: P2)

A student asks a question that does not closely match any entry in the FAQ database.
The system falls back transparently to the LLM, returns a full AI-generated answer, and
indicates in the response that the source is the AI.

**Why this priority**: The FAQ database cannot cover every question. A transparent LLM
fallback ensures students always receive a useful answer regardless of FAQ coverage.

**Independent Test**: Can be tested by calling the FAQ Bot use case with a question
whose words do not match any FAQ entry and asserting the response carries a non-empty
answer with an AI source indicator.

**Acceptance Scenarios**:

1. **Given** a question with no FAQ match, **When** the FAQ Bot executes, **Then** the
   response contains a non-empty answer, the source is the AI, and token count is
   greater than zero.
2. **Given** both a FAQ-matched and an unmatched question in the same session,
   **When** each is asked, **Then** the source indicator correctly distinguishes the two
   response origins.

---

### User Story 3 - Developer Runs the FAQ Bot CLI (Priority: P3)

A developer starts the FAQ Bot CLI entry point, sees a welcome message with the FAQ
count, asks a question that hits the FAQ, asks one that triggers the LLM, then types
`exit` to quit. The two response types are visually distinguished by panel border colour
and a source label.

**Why this priority**: The CLI is the capstone demonstration of the entire Phase 1
system — it shows all components working together in a user-facing interface.

**Independent Test**: Can be fully tested by running the CLI entry point, submitting
one question of each type, and confirming the correct panel colour and source label
appear for each.

**Acceptance Scenarios**:

1. **Given** the FAQ Bot CLI is running and a FAQ-matched question is asked, **Then**
   the answer appears in a green-bordered panel with a label indicating the local
   database source.
2. **Given** the FAQ Bot CLI is running and an unmatched question is asked, **Then**
   the answer appears in a blue-bordered panel with a label indicating AI generation.
3. **Given** the user types `exit`, **Then** the CLI exits cleanly.

---

### Edge Cases

- What happens when the FAQ file cannot be found or contains invalid content? → A
  named data-load error MUST be raised at startup; the CLI MUST print a clear error
  message and exit without starting the main loop.
- What happens when a question contains only punctuation or is a single word? → The
  word-matching algorithm MUST still run; a single-word question can never meet the
  three-word threshold, so the LLM fallback is always triggered.
- What happens when a FAQ entry's question and the user's question share exactly three
  words? → The entry MUST be considered a match; the threshold is inclusive (≥ 3).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The FAQ database MUST contain at least ten entries covering common school
  subject questions across mathematics, science, history, literature, and geography.
- **FR-002**: The FAQ Bot MUST return the stored FAQ answer — with confidence 1.0, zero
  token cost, and a local-database source indicator — when the question shares three or
  more words with a FAQ entry.
- **FR-003**: The FAQ Bot MUST fall back to the LLM and return an AI-sourced response
  when no FAQ entry meets the three-word match threshold.
- **FR-004**: FAQ word matching MUST be deterministic — the same question always
  produces the same match result.
- **FR-005**: The FAQ database MUST be loaded once at startup; it MUST NOT be re-read
  on every question.
- **FR-006**: The CLI MUST display the FAQ count at startup and visually distinguish
  FAQ-sourced responses (green) from LLM-sourced responses (blue).
- **FR-007**: The CLI MUST exit cleanly when the user types `exit` and MUST print a
  clear error and exit with a failure code when the FAQ file is missing or invalid.

### Key Entities

- **FAQ Entry**: A question-answer pair stored in the local database — carries a
  question string and a complete educational answer string.
- **FAQBotUseCase**: The orchestrator that attempts local FAQ lookup first and falls
  back to the LLM when no match is found.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A question sharing three or more words with a FAQ entry returns the FAQ
  answer with confidence 1.0 and zero tokens used, verified without any API call.
- **SC-002**: A question with no FAQ match triggers the LLM and returns a non-empty
  answer with tokens used > 0.
- **SC-003**: The FAQ Bot CLI displays the correct FAQ count at startup and produces
  a green panel for FAQ responses and a blue panel for LLM responses.
- **SC-004**: Starting the CLI with a missing or invalid FAQ file prints an error
  message and exits without entering the main loop.

## Assumptions

- The FAQ file is a static JSON array; there is no mechanism to add or update entries
  at runtime in Phase 1.
- Word matching uses a simple tokenise-and-count approach with punctuation removal;
  semantic similarity matching is deferred to Phase 2.
- The LLM fallback uses the existing `AnswerQuestionUseCase` including dynamic
  confidence scoring from cluster 004.
- The documentation and README updates in this cluster are non-functional deliverables
  that do not affect test outcomes.
