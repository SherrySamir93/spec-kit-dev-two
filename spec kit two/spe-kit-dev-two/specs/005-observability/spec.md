# Feature Specification: LangSmith Observability

**Feature Branch**: `005-observability`

**Created**: 2026-08-28

**Status**: Draft

**Input**: User description: "Instrument all LLM calls with LangSmith tracing so every
call is visible in the LangSmith dashboard enabling debugging, performance monitoring,
and prompt analysis."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - LLM Calls Are Visible in the Observability Dashboard (Priority: P1)

A developer or operator opens the LangSmith dashboard after running the teacher
assistant and sees a trace entry for every LLM call made during that session, including
the input messages, the output, and token usage. No application code changes are
required to view these traces.

**Why this priority**: Without observability, diagnosing incorrect responses, measuring
latency, or analysing prompt effectiveness requires modifying the application and
re-running it. Tracing unlocks all downstream debugging and evaluation workflows.

**Independent Test**: Can be fully tested by setting a valid LangSmith API key,
running any use case, and verifying that a new trace appears in the LangSmith project
dashboard — requires live API access to both OpenAI and LangSmith.

**Acceptance Scenarios**:

1. **Given** a valid LangSmith API key configured, **When** any LLM call executes,
   **Then** a trace entry appears in the LangSmith dashboard for that call.
2. **Given** three LLM call types (standard, streaming, structured), **When** each is
   executed, **Then** each appears as a separately named trace in the dashboard.
3. **Given** no LangSmith API key configured, **When** any LLM call executes,
   **Then** the application completes normally with no error — tracing is silently
   skipped.

---

### User Story 2 - Tracing Is Active From Application Startup (Priority: P2)

A developer starts either CLI entry point and tracing is already active before the
first user input is processed. No manual setup step is needed between launching the
application and the first traced call.

**Why this priority**: Tracing that activates mid-session misses the first calls and
creates an incomplete picture. Startup-time activation ensures every call in a session
is captured.

**Independent Test**: Can be tested by starting a CLI entry point and immediately
sending one question — the resulting trace in the dashboard MUST reflect the first
call, confirming no calls were made before tracing was active.

**Acceptance Scenarios**:

1. **Given** a LangSmith API key is present, **When** a CLI entry point starts,
   **Then** tracing is configured before any LLM call is possible.
2. **Given** a LangSmith API key is absent, **When** a CLI entry point starts,
   **Then** the application starts normally with no warning or error about missing
   tracing configuration.

---

### User Story 3 - Developer Verifies Tracing With a Dedicated Script (Priority: P3)

A developer runs a verification script that makes several real LLM calls and then
prints instructions telling them exactly where to look in the dashboard to confirm
the traces arrived. No guesswork is needed about which project or trace names to
look for.

**Why this priority**: Without a verification script, confirming that tracing is
working requires manual setup and guesswork. A dedicated script makes onboarding and
troubleshooting reproducible.

**Independent Test**: Can be fully tested by running the verification script with a
valid API key and confirming that it prints a dashboard URL, the project name, and the
list of trace names to expect.

**Acceptance Scenarios**:

1. **Given** a valid LangSmith API key, **When** the verification script runs,
   **Then** it makes LLM calls, prints the dashboard URL with the project name, and
   lists the expected trace names.
2. **Given** the script has completed, **When** the developer opens the printed URL,
   **Then** they can find traces matching the printed names in the project.

---

### Edge Cases

- What happens when the LangSmith service is unreachable during a traced call? →
  Tracing MUST fail silently; the LLM call result MUST be returned normally and the
  application MUST NOT crash.
- What happens when `LANGSMITH_API_KEY` is set to an empty string rather than omitted?
  → An empty string MUST be treated the same as absent — tracing is silently skipped.
- What happens when tracing is configured but the LangSmith project does not exist
  yet? → LangSmith creates the project automatically on first trace; no error is
  raised by the application.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every LLM call — standard completion, streaming, and structured output —
  MUST be traceable individually with a distinct name when a LangSmith API key is
  configured.
- **FR-002**: The tracing configuration MUST be activated before any LLM call is made
  in both CLI entry points.
- **FR-003**: When no LangSmith API key is configured, the system MUST start and
  operate normally without any error or warning related to tracing.
- **FR-004**: All LangSmith-related imports and configuration MUST be restricted to the
  infrastructure monitoring layer.
- **FR-005**: The application MUST NOT crash due to any tracing failure, including
  network unreachability of the LangSmith service.
- **FR-006**: A developer MUST be able to run a standalone verification script that
  makes live LLM calls and prints actionable instructions for confirming traces in the
  dashboard.
- **FR-007**: The tracing layer MUST be transparent to callers — no method signatures
  or return types change as a result of adding tracing.

### Key Entities

- **TraceConfiguration**: The set of environment variables required to activate
  LangSmith tracing — API key, project name, and the tracing-enabled flag.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After a session with a valid LangSmith API key, at least one trace entry
  per LLM call type used appears in the configured LangSmith project.
- **SC-002**: Starting either CLI entry point without a LangSmith API key produces
  zero errors or warnings related to observability configuration.
- **SC-003**: No existing method signature, return type, or caller behaviour changes
  as a result of adding tracing decorators.
- **SC-004**: The verification script prints the dashboard URL and expected trace names
  in under 60 seconds on a standard internet connection.

## Assumptions

- LangSmith tracing captures call details asynchronously; the application does not
  wait for trace upload to complete before returning results.
- A LangSmith account and project are available to the developer for manual dashboard
  verification; automated assertion of dashboard contents is out of scope.
- Empty string and absent LangSmith API key are treated identically — tracing is
  disabled in both cases.
- Custom trace metadata, evaluation datasets, and feedback collection are explicitly
  out of scope for Phase 1.
