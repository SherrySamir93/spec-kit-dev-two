# Feature Specification: Intelligence Layer

**Feature Branch**: `004-intelligence-layer`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Build the question classification use case using structured
outputs, upgrade the TeacherAssistantResponse with dynamic confidence scoring, and
establish the full structured output pattern using Pydantic models throughout."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - System Classifies a Student Question by Type (Priority: P1)

A student submits a question and the system categorises it into one of four types
(factual, conceptual, procedural, or opinion) along with a confidence score and a brief
rationale. The classification result is returned as a typed object whose fields can be
accessed directly without parsing.

**Why this priority**: Classification is the gateway to intelligent routing and
personalised responses in later phases. It must be reliable and structured before
routing logic is built on top of it.

**Independent Test**: Can be fully tested by running the classification use case on
sample questions from different categories and asserting each returned object carries
a valid label, a confidence in [0.0, 1.0], and non-empty reasoning — requires live
API access.

**Acceptance Scenarios**:

1. **Given** a factual question, **When** the classification use case executes,
   **Then** the returned object has a non-null label, a confidence between 0.0 and
   1.0, and a non-empty reasoning string.
2. **Given** a question submitted for classification, **When** the result is returned,
   **Then** the label is one of the four valid category values and no other value is
   accepted.
3. **Given** an API failure during classification, **When** the use case executes,
   **Then** a named LLM-specific error is raised.

---

### User Story 2 - Answer Confidence Is Scored Dynamically (Priority: P2)

A student receives an answer and the system provides a confidence score that reflects
the LLM's own self-assessed certainty about that specific answer — not a fixed
placeholder. The total token cost accounts for both the answer generation and the
confidence assessment.

**Why this priority**: Dynamic confidence scoring replaces the hardcoded 0.8 placeholder
introduced in cluster 002. It makes the response metadata meaningful and trustworthy
for callers who act on confidence levels.

**Independent Test**: Can be fully tested by running the Q&A use case on a question
and asserting that the confidence value in the response is a float in [0.0, 1.0]
derived from a structured assessment, not a hardcoded constant.

**Acceptance Scenarios**:

1. **Given** a student question and a generated answer, **When** the Q&A use case
   completes, **Then** the response confidence is a float in [0.0, 1.0] produced by
   a structured self-assessment of that specific answer.
2. **Given** two calls to the Q&A use case, **When** the responses are compared,
   **Then** confidence values MAY differ between calls — they are not fixed.
3. **Given** a Q&A execution that makes two LLM calls, **When** `tokens_used` is
   inspected, **Then** it reflects the combined token count of both calls.

---

### User Story 3 - Developer Inspects Classification Results Across Question Types (Priority: P3)

A developer runs a standalone experiment script that submits a set of sample questions
spanning different types and subjects, then displays the classification result for each
in a formatted table including the category label, confidence, and a preview of the
reasoning.

**Why this priority**: The experiment provides immediate visibility into classification
quality and distribution across question types before routing logic is built on it in
a later phase.

**Independent Test**: Can be fully tested by running the experiment script and
confirming a formatted table appears with one row per sample question — requires live
API access.

**Acceptance Scenarios**:

1. **Given** a running experiment script with a valid API key, **When** executed,
   **Then** a formatted table appears with one row per question showing the label,
   confidence, and reasoning preview.
2. **Given** the experiment's sample questions, **When** results are reviewed,
   **Then** at least two different category labels appear, demonstrating the
   classifier distinguishes between question types.

---

### Edge Cases

- What happens when the LLM returns a classification label not in the four valid
  categories? → The structured output contract enforces valid values; an invalid label
  MUST cause the call to fail rather than silently pass through.
- What happens if the confidence scoring call fails after the answer is already
  generated? → A named LLM-specific error MUST be raised; the partially generated
  response MUST NOT be returned with a stale or placeholder confidence value.
- What happens when a question is genuinely ambiguous between categories? → The LLM
  returns its best classification with a lower confidence score; the system MUST
  accept and return that result without special handling.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST classify a student question into exactly one of four
  categories: factual, conceptual, procedural, or opinion.
- **FR-002**: The classification result MUST be returned as a typed object with three
  directly accessible fields: category label, confidence score, and reasoning.
- **FR-003**: The classification MUST use a schema-validated structured output call;
  free-text response parsing MUST NOT be used.
- **FR-004**: The Q&A use case MUST replace the hardcoded confidence placeholder with
  a dynamically scored value derived from a structured self-assessment of the generated
  answer.
- **FR-005**: The confidence assessment MUST receive both the original question and the
  generated answer to produce an informed score.
- **FR-006**: The `tokens_used` field in the Q&A response MUST reflect the combined
  token count of all LLM calls made during that execution.
- **FR-007**: A developer MUST be able to run a standalone experiment that classifies
  a set of sample questions and displays results in a formatted table.
- **FR-008**: The confidence scoring mechanism MUST remain internal to the Q&A use
  case and MUST NOT be exposed as a public callable.

### Key Entities

- **QuestionClassification**: The result of classifying a student question — carries
  a category label (one of four valid values), a confidence score (0.0–1.0), and a
  reasoning string explaining the classification.
- **ConfidenceRating**: An internal assessment of answer quality — carries a score
  (0.0–1.0) and a reasoning string. Used exclusively within the Q&A use case.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of classification results carry a label from the valid set of four
  categories — no invalid labels are accepted or returned.
- **SC-002**: The Q&A use case produces a response whose confidence value is in
  [0.0, 1.0] and is not hardcoded to a fixed constant across repeated calls.
- **SC-003**: The `tokens_used` value in the Q&A response is greater than the token
  count from the answer call alone, confirming both calls are counted.
- **SC-004**: The classifier experiment produces a table with one row per sample
  question, each row containing a valid label, a numeric confidence, and non-empty
  reasoning.
- **SC-005**: 100% of structured output calls that return an invalid schema raise an
  error — no malformed objects are silently passed to callers.

## Assumptions

- Both classification and confidence scoring require live OpenAI API access; neither
  can be validated fully offline.
- The confidence scoring call is an LLM self-assessment and may not be perfectly
  calibrated; accuracy of the score is not a success criterion in Phase 1.
- Classification routing (acting on the label to choose a different response path) is
  explicitly out of scope for this feature and will be addressed in a later cluster.
- The experiment script uses five representative sample questions; the specific
  questions are chosen by the implementer to span at least two different categories.
