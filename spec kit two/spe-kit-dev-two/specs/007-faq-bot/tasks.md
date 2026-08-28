---

description: "Task list for FAQ Bot and Documentation implementation"
---

# Tasks: FAQ Bot and Documentation

**Input**: Design documents from `/specs/007-faq-bot/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/faq-bot-api.md](contracts/faq-bot-api.md),
[quickstart.md](quickstart.md)

**Tests**: No test tasks — FAQ word matching is fully testable offline via quickstart
steps; CLI is verified with live API (step 6).

**Organization**: Tasks are grouped by user story to enable independent implementation
and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US3)
- Exact file paths in every task description

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the `docs/wiki/` directory (new top-level documentation tree). All
other required directories exist from prior clusters.

- [x] T001 Create `docs/wiki/` directory (will be populated in Phase 5)

---

## Phase 2: Foundational (Blocking Prerequisite)

**Purpose**: Populate `data/faq.json` with 10 realistic FAQ entries — required before
`FAQBotUseCase` can be loaded and tested.

**⚠️ CRITICAL**: `FAQBotUseCase` loads the FAQ file at construction time. T002 cannot
be verified without this data in place.

- [x] T002 Replace the empty `[]` in `data/faq.json` with a JSON array of 10 FAQ
  objects (`{"question": str, "answer": str}`) covering 2 entries each for
  mathematics, science, history, literature, and geography; each question MUST be
  written as a realistic student query in natural language with a complete educational
  answer of 2–4 sentences

**Checkpoint**: `data/faq.json` is valid JSON, contains exactly 10 objects, and each
has `"question"` and `"answer"` string fields.

---

## Phase 3: User Story 1 — Student Gets an Instant FAQ Answer (Priority: P1) 🎯 MVP

**Goal**: A question sharing ≥3 words with a FAQ entry returns the stored answer with
`confidence=1.0`, `tokens_used=0`, and `sources_used=["faq_database"]` — fully
deterministic, no API call.

**Independent Test**: Run quickstart.md steps 1–5 (all offline after T002 is done).

### Implementation for User Story 1

- [x] T003 [US1] Create `src/teacher_assistant/application/use_cases/faq_bot.py`
  with `FAQBotUseCase`:
  imports: `import json, string` from stdlib; `Path` from `pathlib`;
  `FAQLoadError`, `StudentQuestion`, `TeacherAssistantResponse`, `AnswerQuestionUseCase`,
  `OpenAIClient`;
  `__init__(self, client: OpenAIClient, faq_path: str = "data/faq.json") -> None` —
  wraps `Path(faq_path).read_text()` + `json.loads()` in try/except catching
  `FileNotFoundError` → `FAQLoadError(f"FAQ file not found: {faq_path}")` and
  `json.JSONDecodeError` → `FAQLoadError(f"FAQ file is not valid JSON: {exc}")`;
  stores `self._faq` and creates `self._use_case = AnswerQuestionUseCase(client)`;
  `find_faq_match(self, question: str) -> str | None` — tokenises both strings
  with `set(text.lower().translate(str.maketrans("", "", string.punctuation)).split())`,
  returns first FAQ entry's `"answer"` when intersection ≥ 3, else `None`;
  `execute(self, question: StudentQuestion) -> TeacherAssistantResponse` — calls
  `find_faq_match(question.content)`; on match: returns
  `TeacherAssistantResponse(question_id=question.question_id, answer=match,
  confidence=1.0, tokens_used=0, sources_used=["faq_database"],
  model_used="faq_local")`; on no match: calls
  `self._use_case.execute(question)` and returns its result with
  `sources_used=["llm"]`

**Checkpoint**: User Story 1 (and US2) independently verifiable — run quickstart.md
steps 1–5 (all offline; step 5 uses FAQ path so no real API call is made).

---

## Phase 4: User Story 2 — Student Gets LLM Answer When No FAQ Match (Priority: P2)

**Goal**: A question with no FAQ match transparently falls back to the LLM and returns
a response with `sources_used=["llm"]`.

US2 is **fully satisfied by T003**. The `execute()` method's no-match branch calls
`AnswerQuestionUseCase` and sets `sources_used=["llm"]`. No additional implementation
is required.

**Checkpoint**: Step 5 in quickstart.md exercises the FAQ match path; the LLM fallback
path is verified by step 6 (live API — any question not in the FAQ).

---

## Phase 5: User Story 3 — Developer Runs the FAQ Bot CLI (Priority: P3)

**Goal**: CLI shows FAQ count at startup, green panel for FAQ answers, blue panel for
LLM answers, exits on `exit` command, exits with code 1 on `FAQLoadError`.

**Independent Test**: Run `python src/teacher_assistant/main_faq.py` with live API key
(quickstart.md step 6).

### Implementation for User Story 3

- [x] T004 [US3] Create `src/teacher_assistant/main_faq.py`:
  imports: `sys`, `uuid`, `Console`, `Panel`, `Prompt`, `Settings`, `OpenAIClient`,
  `FAQBotUseCase`, `FAQLoadError`, `StudentQuestion`, `configure_langsmith`;
  `main() -> None` — create `settings = Settings()`, call `configure_langsmith(settings)`;
  wrap `bot = FAQBotUseCase(OpenAIClient(settings))` in try/except `FAQLoadError`:
  on error: `console.print(str(e))` then `sys.exit(1)`;
  print welcome: `Panel(f"FAQ Teacher Assistant — {len(bot._faq)} FAQ entries loaded")`;
  loop: `user_input = Prompt.ask("[You]")`, skip empty, break on `"exit"` with goodbye
  Panel;
  `question = StudentQuestion(content=user_input)`;
  `response = bot.execute(question)`;
  if `"faq_database" in response.sources_used`:
    `console.print(Panel(response.answer, border_style="green"))`;
    `console.print("[green][FAQ] Answer found in local database[/green]")`;
  else:
    `console.print(Panel(response.answer, border_style="blue"))`;
    `console.print("[blue][LLM] Answer generated by AI[/blue]")`;
  `console.print(f"Confidence: {response.confidence:.2f}")`;
  wrap in `if __name__ == "__main__"` guard

---

## Phase 6: Polish & Cross-Cutting Concerns

- [x] T005 [P] Run quickstart.md steps 1–5 (all offline) to validate FAQ loading,
  word matching, no-match None return, FAQLoadError on missing file, and FAQ-hit
  response metadata
- [x] T006 [P] Create `docs/wiki/month-1-learnings.md` with six required sections:
  Key Concepts Learned, Architecture Decisions (table), Tools and Libraries (table),
  Code Patterns Established, Challenges and Solutions (table), Phase 2 Preparation;
  populate each section with concrete content reflecting the 7 clusters built in
  Phase 1
- [x] T007 [P] Create `README.md` at project root with: project title and one-paragraph
  description; Prerequisites section (Python 3.11+, OpenAI API key); Installation
  section (`pip install -e .`, `cp .env.example .env`); Running commands section
  (main.py, main_stream.py, main_faq.py); Running evaluations section
  (manual_eval.py, deepeval_suite.py)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: T001 — create docs/wiki/ directory
- **Foundational (Phase 2)**: T002 — populate faq.json; no code dependencies
- **US1 (Phase 3)**: T003 depends on T002 (FAQ file must exist for offline testing)
- **US2 (Phase 4)**: No tasks — fully satisfied by T003
- **US3 (Phase 5)**: T004 depends on T003 (imports FAQBotUseCase)
- **Polish (Phase 6)**: T005 depends on T002 and T003; T006 and T007 are independent
  documentation tasks that can run in parallel with any other phase

### User Story Dependencies

- **US1 (P1)**: Depends on T002 (data) + T003 (code)
- **US2 (P2)**: Satisfied by T003 — no dependency on US3
- **US3 (P3)**: Depends on T003

### Parallel Opportunities

```text
# T006 and T007 are documentation — fully independent of code tasks:
Task T005: Run quickstart offline validation
Task T006: Create docs/wiki/month-1-learnings.md
Task T007: Create README.md
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 (Setup — docs/wiki directory)
2. Complete T002 (Foundational — populate faq.json)
3. Complete T003 (FAQBotUseCase)
4. **STOP and VALIDATE**: run quickstart.md steps 1–5 offline
5. Continue T004 (US3 CLI) → T005/T006/T007 (Polish, parallel)

### Full Delivery Order

T001 → T002 → T003 → T004 → T005 / T006 / T007 (parallel)
