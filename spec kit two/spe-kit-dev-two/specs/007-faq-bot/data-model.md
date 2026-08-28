# Data Model: FAQ Bot

**Feature**: 007-faq-bot
**Date**: 2026-08-28

---

## Entity: FAQ Entry (data/faq.json)

A question-answer pair stored in the local FAQ database. The file is a JSON array of
these objects, loaded once at startup.

| Field | Type | Required | Description |
|---|---|---|---|
| `question` | `string` | yes | A realistic student question written in natural language |
| `answer` | `string` | yes | A complete educational answer to the question |

**File location**: `data/faq.json`
**Minimum entries**: 10
**Initial state**: Populated (replaces the empty `[]` placeholder from cluster 001)

---

## Sample FAQ Entries (one per subject, illustrative)

| Subject | Example Question |
|---|---|
| Mathematics | "What is the Pythagorean theorem and how do you use it?" |
| Science | "What is photosynthesis and why is it important?" |
| History | "When did the First World War begin and what caused it?" |
| Literature | "What is the main theme of Romeo and Juliet?" |
| Geography | "What is the longest river in the world and where is it?" |

Full 10-entry list is defined in the implementation.

---

## FAQBotUseCase Response Behaviour

Depending on whether a FAQ match is found, `execute()` returns `TeacherAssistantResponse`
with different field values:

| Field | FAQ hit | LLM fallback |
|---|---|---|
| `answer` | FAQ entry's `"answer"` string | LLM-generated text |
| `confidence` | `1.0` | Dynamic (from `ConfidenceRating`) |
| `tokens_used` | `0` | Sum of both LLM calls |
| `sources_used` | `["faq_database"]` | `["llm"]` |
| `model_used` | `"faq_local"` | `settings.openai_model` |

---

## Word Matching Algorithm

```
Input: user_question (str), faq_question (str)

1. Clean both strings:
   - Lowercase
   - Remove all ASCII punctuation (string.punctuation)
   - Split on whitespace → set of tokens

2. Compute: match_count = len(user_tokens ∩ faq_tokens)

3. Return: match_count ≥ 3  →  FAQ answer
           match_count < 3  →  None (triggers LLM fallback)
```

**Determinism guarantee**: The algorithm produces identical output for identical input
because set intersection is order-independent and the tokenisation has no random
component.
