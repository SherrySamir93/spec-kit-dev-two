# Implementation Plan: FAQ Bot and Documentation

**Branch**: `007-faq-bot` | **Date**: 2026-08-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/007-faq-bot/spec.md`

## Summary

Populate `data/faq.json` with 10 realistic FAQ entries. Implement `FAQBotUseCase`
with word-matching FAQ lookup (≥3 tokens, punctuation stripped) and transparent LLM
fallback via `AnswerQuestionUseCase`. Add `main_faq.py` CLI with green/blue panel
distinction and FAQ-count welcome message. Create `docs/wiki/month-1-learnings.md`
and `README.md` as Phase 1 capstone documentation. No new external dependencies.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: stdlib `json`, `string`, `pathlib` for FAQ loading/matching;
rich, pydantic already in `pyproject.toml` — no additions needed

**Storage**: `data/faq.json` — static read-only JSON array; loaded once at startup

**Testing**: No tests requested; FAQ word-matching fully testable offline

**Target Platform**: Local CLI; LLM fallback requires live OpenAI API access

**Project Type**: CLI application extension + static data + capstone documentation

**Performance Goals**: FAQ lookup is O(n) over entries with sub-millisecond response;
LLM fallback unchanged from cluster 004

**Constraints**:
- `FAQBotUseCase` MUST NOT import chromadb or any vector database — word matching only
- FAQ loaded once at `__init__`; not re-read per call
- FAQ matching is deterministic — identical input always produces identical output
- `main_faq.py` MUST catch `FAQLoadError` and exit with code 1 without entering loop

**Scale/Scope**: 10 FAQ entries; single-developer Phase 1 capstone

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Clean Architecture | ✅ PASS | `FAQBotUseCase` → application/use_cases/; `main_faq.py` is composition root; data file in data/ |
| II. Language and Type Safety | ✅ PASS | Full type annotations; `find_faq_match() -> str \| None` correctly typed |
| III. Dependency & Config Management | ✅ PASS | No new deps; FAQ path is a constructor default, not hardcoded |
| IV. Code Quality and Isolation | ✅ PASS | `AnswerQuestionUseCase` injected via client; FAQ loading in constructor not domain; `FAQLoadError` raised at boundary |
| V. CLI and Observability | ✅ PASS | `rich.Panel(border_style=...)` for colour distinction; `Prompt.ask()`; `"exit"` quits |

No violations.

## Project Structure

### Documentation (this feature)

```text
specs/007-faq-bot/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output
├── quickstart.md        ← Phase 1 output
├── contracts/
│   └── faq-bot-api.md   ← Phase 1 output
└── tasks.md             ← tasks command (not created here)
```

### Source Code (new / modified files this feature)

```text
data/
└── faq.json                                   (MODIFIED: populate 10 entries)

src/teacher_assistant/
├── application/
│   └── use_cases/
│       └── faq_bot.py                         (NEW)
└── main_faq.py                                (NEW)

docs/
└── wiki/
    └── month-1-learnings.md                   (NEW: capstone documentation)

README.md                                      (NEW: project root)
```

**Structure Decision**: `docs/wiki/` created as a new top-level documentation
directory. All source files slot into the existing constitution-prescribed hierarchy.
