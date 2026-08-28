# Research: FAQ Bot and Documentation

**Feature**: 007-faq-bot
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: Punctuation Removal for Word Matching

**Decision**: Use `str.translate(str.maketrans("", "", string.punctuation))` to strip
all punctuation from both the user question and each FAQ question before tokenising.
Split on whitespace and lowercase the result.

```python
import string
def _tokenise(text: str) -> set[str]:
    clean = text.lower().translate(str.maketrans("", "", string.punctuation))
    return set(clean.split())
```

Match condition: `len(_tokenise(question) & _tokenise(faq_question)) >= 3`.

**Rationale**: `string.punctuation` covers all ASCII punctuation characters. The
`translate`/`maketrans` approach is a single O(n) pass with no regex or external
dependency. Using a `set` intersection makes the three-word threshold check O(1).

**Alternatives considered**:
- `re.sub(r'[^\w\s]', '', text)`: works but introduces regex dependency and is slower
- `unicodedata.category`: handles Unicode punctuation but overkill for the English FAQ

---

## Decision 2: FAQ Loading with FAQLoadError

**Decision**: In `FAQBotUseCase.__init__()`:
```python
try:
    raw = Path(faq_path).read_text(encoding="utf-8")
    self._faq: list[dict] = json.loads(raw)
except FileNotFoundError as exc:
    raise FAQLoadError(f"FAQ file not found: {faq_path}") from exc
except json.JSONDecodeError as exc:
    raise FAQLoadError(f"FAQ file is not valid JSON: {exc}") from exc
```

**Rationale**: Wrapping `FileNotFoundError` and `JSONDecodeError` as `FAQLoadError`
satisfies the constitution's boundary-error rule and gives callers a single named
exception type to handle. `Path.read_text()` with explicit `utf-8` encoding is safe
and idiomatic.

**Alternatives considered**:
- `open()` + `json.load()`: equivalent but slightly more verbose
- Returning `None` on failure: silences errors at construction time; error should be
  immediate so the CLI can exit cleanly

---

## Decision 3: TeacherAssistantResponse for FAQ Hits

**Decision**: For a FAQ hit, construct `TeacherAssistantResponse` directly with:
- `question_id` from `question.question_id`
- `answer` from the matched FAQ entry's `"answer"` string
- `confidence = 1.0`
- `tokens_used = 0`
- `sources_used = ["faq_database"]`
- `model_used = "faq_local"`
- `created_at` auto-set by the model default

**Rationale**: Using the same `TeacherAssistantResponse` type for both FAQ and LLM
responses keeps the use case interface consistent — callers inspect `sources_used` to
distinguish origin without needing to check the response type. The `"faq_local"` model
name is a sentinel that makes tracing/evaluation logs immediately readable.

**Alternatives considered**:
- A separate `FAQResponse` type: would require callers to handle a union type;
  unnecessary for Phase 1

---

## Decision 4: rich Panel Border Colour

**Decision**: Use `Panel(answer, border_style="green", ...)` for FAQ responses and
`Panel(answer, border_style="blue", ...)` for LLM responses.

**Rationale**: `border_style` is the idiomatic rich kwarg for changing panel border
colour. It is applied as a rich style string and supports all named colours. No markup
in the panel content is needed.

**Alternatives considered**:
- Wrapping content in `[green]...[/green]` markup: colours the text, not the border
- Custom `Console` themes: overkill for two colours

---

## Decision 5: main_faq.py FAQLoadError Handling

**Decision**: Wrap `FAQBotUseCase(client)` construction in a try/except for
`FAQLoadError`. On error: print the error message via `console.print()` and call
`sys.exit(1)`. The main loop never starts.

**Rationale**: An exit code of 1 signals failure to the shell without raising an
unhandled exception. Using `console.print()` ensures rich formatting for the error
message, consistent with the constitution's "no bare print" rule.

---

## Decision 6: FAQ Entry Design

**Decision**: Write 10 FAQ entries covering the same five subjects as the evaluation
suite (mathematics, science, history, literature, geography — 2 per subject), using
realistic student question phrasing with complete educational answers.

**Rationale**: Aligning FAQ subjects with the evaluation suite means evaluation test
cases that hit the FAQ can be verified against expected answers deterministically.
Realistic phrasing ensures the word-matching algorithm is tested against natural
language rather than keyword lists.
