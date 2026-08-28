# Feature Specification: Evaluation Suite

**Feature Branch**: `006-evaluation`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Build a two-tier evaluation system: a manual keyword-based
evaluation script for quick checks and a formal automated test suite for answer quality
measurement."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Developer Runs a Quick Sanity Check on Answer Quality (Priority: P1)

A developer runs a lightweight evaluation script against a fixed set of ten questions
covering five academic subjects. For each question the script calls the live assistant,
applies a simple keyword check against an expected answer, and displays a colour-coded
results table with a summary pass rate. No LLM-based scoring is involved — the check
completes quickly.

**Why this priority**: A fast, low-cost sanity check is the first line of quality
assurance. It catches regressions immediately without waiting for the slower automated
suite and without incurring extra LLM calls for scoring.

**Independent Test**: Can be fully tested by running the manual evaluation script with
a live API key and confirming a ten-row table plus a summary line appear — the check is
self-contained and requires no additional infrastructure.

**Acceptance Scenarios**:

1. **Given** a valid API key and ten test cases, **When** the manual evaluation script
   runs, **Then** a formatted table appears with one row per test case showing the
   question, expected answer excerpt, actual answer excerpt, and a pass/fail indicator.
2. **Given** the script has finished, **When** the summary is inspected, **Then** it
   shows the count of passed cases out of ten in a human-readable form.
3. **Given** a test case where the actual answer contains at least two words from the
   expected answer, **When** the pass criterion is evaluated, **Then** that case is
   marked as passed.

---

### User Story 2 - Developer Measures Answer Quality With a Formal Metric (Priority: P2)

A developer runs the automated evaluation suite against the same ten questions. The
suite uses a relevancy-based metric with a defined threshold to score each answer,
saves all results with a timestamp to a JSON file, and prints a summary of the average
score and the number of cases that met the threshold.

**Why this priority**: Keyword heuristics cannot detect fluent but irrelevant answers.
A metric-based suite provides a calibrated, repeatable quality signal that can trend
over time and catch subtler regressions.

**Independent Test**: Can be fully tested by running the evaluation suite script and
verifying that a `results.json` file is produced with the correct structure and that a
summary is printed to the console.

**Acceptance Scenarios**:

1. **Given** a valid API key and ten test cases, **When** the evaluation suite runs,
   **Then** a `results.json` file is created containing a run timestamp, total count,
   pass count, pass rate, and the individual result for each test case.
2. **Given** the suite has completed, **When** the console output is read, **Then** it
   shows the average relevancy score and the count of cases that met the threshold.
3. **Given** a `results.json` from a previous run, **When** the suite runs again,
   **Then** the file is overwritten with updated results and a new timestamp.

---

### User Story 3 - Evaluation Results Are Structured and Inspectable (Priority: P3)

A developer or tooling consumer inspects an evaluation result and can access each
field — test case identifier, original question, expected answer, actual answer, pass
status, score, metric name, and evaluation timestamp — directly by name without
parsing strings.

**Why this priority**: Structured result objects enable programmatic downstream
consumption (reporting, trend analysis, CI gates) without fragile text extraction.
They are the foundation for any future evaluation pipeline automation.

**Independent Test**: Can be fully tested offline by constructing an `EvaluationResult`
instance and asserting that all fields are accessible by name — no API call required.

**Acceptance Scenarios**:

1. **Given** an `EvaluationResult` constructed with all required fields, **When** any
   field is accessed by name, **Then** the correct value is returned.
2. **Given** an `EvaluationResult` with optional fields (`score`, `metric_name`) omitted,
   **When** the object is constructed, **Then** no error is raised and those fields
   default to `None`.

---

### Edge Cases

- What happens when the automated suite fails to run entirely (e.g., DeepEval
  misconfiguration)? → An evaluation-specific error MUST be raised rather than a
  generic exception.
- What happens when an actual answer is empty or very short? → The keyword check MUST
  still apply the two-word rule; an empty answer fails automatically. The automated
  suite passes the empty answer to the metric which scores it accordingly.
- What happens when `results.json` already exists from a previous run? → It MUST be
  silently overwritten with the current run's results.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The manual evaluation script MUST assess ten questions spanning five
  academic subjects (two per subject) using a keyword heuristic.
- **FR-002**: A test case MUST be marked as passed when at least two words from the
  expected answer appear (case-insensitively) in the actual answer.
- **FR-003**: The manual evaluation script MUST display results in a colour-coded table
  and print a summary pass count.
- **FR-004**: The automated suite MUST score each answer using a relevancy metric with
  a defined threshold and collect all scores.
- **FR-005**: The automated suite MUST save all results, including a run timestamp,
  total count, pass count, pass rate, and per-case details, to a JSON file.
- **FR-006**: Both evaluation scripts MUST use the same ten questions so results are
  comparable across tiers.
- **FR-007**: The evaluation result MUST be a structured object with eight fields
  accessible by name: test-case identifier, question, expected answer, actual answer,
  pass status, score, metric name, and evaluation timestamp.
- **FR-008**: All metric-evaluation library imports MUST be restricted to the
  infrastructure evaluation layer.

### Key Entities

- **EvaluationResult**: A structured record of one evaluated test case — carries a
  case identifier, the question and answers, a pass/fail flag, an optional numeric
  score, an optional metric name, and the evaluation timestamp.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The manual evaluation script produces a ten-row results table and a
  summary line in a single run without error.
- **SC-002**: The automated suite produces a `results.json` file whose structure
  contains all required top-level keys after a successful run.
- **SC-003**: `EvaluationResult` instances are constructable with optional fields
  absent — zero errors on construction.
- **SC-004**: Running the automated suite twice overwrites `results.json` with a
  later timestamp, confirming the file is not appended to.

## Assumptions

- Both evaluation scripts require a live OpenAI API key; offline operation is not
  possible for the answer-generation step.
- The ten test questions are hardcoded in the scripts; no external test-case file or
  database is needed in Phase 1.
- The keyword heuristic in the manual script is intentionally simple — it is not
  expected to be a high-precision pass criterion.
- The automated suite's threshold value is fixed at 0.7 in Phase 1; making it
  configurable is out of scope.
- `FaithfulnessMetric`, Ragas evaluation, and CI/CD integration are explicitly deferred
  to later phases.
