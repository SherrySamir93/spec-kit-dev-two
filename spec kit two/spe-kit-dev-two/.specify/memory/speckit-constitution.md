# Project Constitution — Teacher Assistant Phase 1

## Project Identity
Name: teacher-assistant-phase-1
Purpose: Foundational AI Teacher Assistant Agent built with
clean architecture, OpenAI API, LangSmith monitoring,
DeepEval evaluation, and Pydantic structured outputs.

## Architecture Principles
- Clean Architecture with strict layer separation
- Dependency Rule: Domain ← Application ← Infrastructure ← main.py
- Domain layer has zero external dependencies
- Application layer imports domain only
- Infrastructure layer implements domain interfaces
- main.py is the composition root — wires all dependencies

## Language and Runtime
- Python 3.11+
- Type hints on every function signature
- Docstrings on every class and public method
- snake_case for files, folders, functions, variables
- PascalCase for class names

## Folder Structure
src/teacher_assistant/
├── domain/
│   ├── models.py          → All Pydantic domain models
│   ├── interfaces.py      → Abstract base classes
│   ├── exceptions.py      → Custom domain exceptions
│   └── prompts.py         → All prompt string constants
├── application/
│   ├── use_cases/         → One file per use case
│   └── services/          → Shared stateful services
├── infrastructure/
│   ├── llm/               → OpenAI client only
│   ├── monitoring/        → LangSmith tracing
│   └── evaluation/        → DeepEval runner
│   └── config/            → Settings class
└── main.py                → CLI entry point

## Dependency Management
- pyproject.toml only — no requirements.txt
- pydantic-settings for all configuration
- All secrets loaded from .env via Settings class
- Never hardcode API keys, model names, or URLs

## Code Quality Rules
- Dependency injection — never instantiate dependencies
  inside classes
- All OpenAI SDK imports restricted to infrastructure/llm/
- All errors from external services caught and re-raised
  as domain exceptions defined in domain/exceptions.py
- No business logic in infrastructure layer
- No I/O operations in domain layer

## CLI and Formatting Rules
- rich library for all CLI output formatting
- Never use bare print() for user-facing output
- Use rich.panel.Panel for responses
- Use rich.table.Table for tabular data
- Use rich.prompt.Prompt.ask() for user input
- User types "exit" to quit any CLI loop