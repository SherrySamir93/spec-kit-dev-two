# Teacher Assistant — Phase 1

An AI-powered teacher assistant chatbot built with clean architecture, OpenAI API,
LangSmith observability, DeepEval automated evaluation, and a local FAQ database.
Phase 1 delivers a fully functional CLI assistant with conversation memory, question
classification, dynamic confidence scoring, keyword-based FAQ lookup with LLM fallback,
and a two-tier evaluation suite.

---

## Prerequisites

- Python 3.11 or later
- An [OpenAI API key](https://platform.openai.com/api-keys)
- (Optional) A [LangSmith API key](https://smith.langchain.com) for tracing

---

## Installation

```bash
pip install -e .
cp .env.example .env
# Edit .env and set OPENAI_API_KEY (and optionally LANGSMITH_API_KEY)
```

---

## Running the Assistant

**Standard chatbot** (full response after generation):
```bash
python -m teacher_assistant.main
```

**Streaming chatbot** (tokens appear as they are generated):
```bash
python src/teacher_assistant/main_stream.py
```

**FAQ Bot** (local database lookup with LLM fallback):
```bash
python src/teacher_assistant/main_faq.py
```

---

## Running Evaluations

**Manual keyword evaluation** (fast heuristic, 10 test cases):
```bash
python tests/evaluation/manual_eval.py
```

**Automated DeepEval suite** (relevancy scoring, saves `tests/evaluation/results.json`):
```bash
python tests/evaluation/deepeval_suite.py
```

---

## Parameter Experiments

```bash
python experiments/parameter_comparison.py   # temperature and max_tokens sweep
python experiments/classifier_test.py        # question classification across subjects
python experiments/langsmith_verify.py       # verify LangSmith traces (requires LANGSMITH_API_KEY)
```

---

## Project Structure

```
src/teacher_assistant/
├── domain/          # Models, exceptions, prompts (zero external deps)
├── application/     # Use cases and services (domain imports only)
├── infrastructure/  # OpenAI client, LangSmith, DeepEval, Settings
├── main.py          # Non-streaming CLI
├── main_stream.py   # Streaming CLI
└── main_faq.py      # FAQ Bot CLI
```
