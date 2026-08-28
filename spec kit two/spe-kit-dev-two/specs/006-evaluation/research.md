# Research: Evaluation Suite

**Feature**: 006-evaluation
**Date**: 2026-08-28
**Status**: Complete — no NEEDS CLARIFICATION items from Technical Context

---

## Decision 1: EvaluationResult as Pydantic BaseModel

**Decision**: `EvaluationResult` inherits from `BaseModel` in `domain/models.py`.
`score: float | None = None` and `metric_name: str | None = None` are optional with
`None` defaults. `evaluated_at: datetime = Field(default_factory=datetime.utcnow)`.

**Rationale**: Pydantic models provide free JSON serialisation via `.model_dump()`,
which is needed to write `results.json`. Consistent with all other domain models in
the project. Optional fields with `None` defaults satisfy SC-003 (constructable without
them).

**Alternatives considered**:
- `dataclasses.dataclass`: no built-in `.model_dump()`; would require a custom
  serialiser for JSON output
- Plain `dict`: untyped; violates FR-007 (fields accessible by name on a typed object)

---

## Decision 2: DeepEval Scoring Approach — metric.measure() Per Case

**Decision**: In `DeepEvalRunner.run_suite()`, create one `AnswerRelevancyMetric`
instance with `threshold=0.7` and call `metric.measure(test_case)` for each
`LLMTestCase` individually. Read `metric.score` and `metric.is_successful()` after
each call.

**Rationale**: The per-case `metric.measure()` approach gives direct access to the
score and success flag immediately after each call, without needing to parse a batch
result object. It is simpler to wrap in try/except for `EvaluationError` handling and
maps cleanly to the `EvaluationResult` fields.

**Alternatives considered**:
- `deepeval.evaluate([test_cases], [metric])`: batch approach; result object structure
  varies by deepeval version; harder to catch per-case errors and map to
  `EvaluationResult`

---

## Decision 3: Keyword Heuristic Implementation

**Decision**: In `manual_eval.py`, the pass criterion is:
```python
expected_words = set(expected_answer.lower().split())
actual_words = set(actual_answer.lower().split())
passed = len(expected_words & actual_words) >= 2
```

**Rationale**: Set intersection counts unique matching words case-insensitively.
"At least 2 words from expected_answer appear in actual_answer" maps directly to
`len(intersection) >= 2`. Splitting on whitespace is sufficient for a heuristic check.
Short stop-words (e.g., "a", "the", "is") may match trivially — this is acceptable
per the spec which acknowledges the heuristic is intentionally simple.

**Alternatives considered**:
- Checking for substrings: "contain" matching is sensitive to word boundaries and
  inflection; set intersection is more robust
- `difflib.SequenceMatcher`: more complex than needed for a simple keyword count

---

## Decision 4: Rich Table Row Styling

**Decision**: Pass `style="green"` or `style="red"` as the final positional argument
to `table.add_row(...)` in `manual_eval.py`. Use `"✅"` and `"❌"` Unicode characters
in the Passed column text.

**Rationale**: `rich.Table.add_row()` accepts an optional `style` keyword argument
that applies a colour to the entire row. This is the idiomatic rich approach and
requires no extra widgets or markup within the cell content.

**Alternatives considered**:
- Inline markup in cell strings (`[green]text[/green]`): adds noise to cell content
  strings; `style=` on the row is cleaner

---

## Decision 5: results.json Serialisation

**Decision**: Use `json.dump()` with a custom `default` converter:
`default=lambda o: o.isoformat() if hasattr(o, 'isoformat') else str(o)`.
Top-level structure: `{"run_at": ISO_str, "total": 10, "passed": N, "pass_rate": float,
"results": [result.model_dump(mode="json") for result in results]}`.

**Rationale**: `model_dump(mode="json")` converts all Pydantic-typed fields to
JSON-serialisable types (including `datetime` → ISO string). Using `mode="json"` is
the cleanest Pydantic v2 approach and avoids manual datetime handling.

**Alternatives considered**:
- `model.model_dump()` without `mode="json"`: returns raw Python `datetime` objects
  which `json.dump` cannot serialise without a custom `default`
- `model.model_dump_json()` + `json.loads()`: round-trips through a JSON string; less
  readable

---

## Decision 6: DeepEvalRunner Internal Use Case Creation

**Decision**: `DeepEvalRunner.__init__(client: OpenAIClient)` creates
`self._use_case = AnswerQuestionUseCase(client)` internally. The use case is not
exposed publicly.

**Rationale**: The spec signature is `__init__(client: OpenAIClient) -> None`,
implying the runner manages the use case internally. Accepting the use case as a
constructor argument would require callers to know about it, adding unnecessary
wiring complexity for a class whose only callers are evaluation scripts.

**Alternatives considered**:
- `__init__(use_case: AnswerQuestionUseCase)`: explicit injection; cleaner in theory
  but the spec signature takes `client`, not `use_case`
