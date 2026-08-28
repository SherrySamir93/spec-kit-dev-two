# Spec: Project Scaffold

## Overview
Set up the complete Python project environment for the
Teacher Assistant Phase 1 project including all
dependencies, configuration system, folder structure,
and base exception hierarchy.

## Behaviour

### Project Structure
- pyproject.toml defines the project with
  Python 3.11+ requirement
- All folders under src/ contain __init__.py files:
  src/teacher_assistant/__init__.py
  src/teacher_assistant/domain/__init__.py
  src/teacher_assistant/application/__init__.py
  src/teacher_assistant/application/use_cases/__init__.py
  src/teacher_assistant/application/services/__init__.py
  src/teacher_assistant/infrastructure/__init__.py
  src/teacher_assistant/infrastructure/llm/__init__.py
  src/teacher_assistant/infrastructure/monitoring/__init__.py
  src/teacher_assistant/infrastructure/evaluation/__init__.py
  src/teacher_assistant/infrastructure/config/__init__.py
- tests/ folder created with tests/__init__.py
- tests/evaluation/ folder created
- experiments/ folder created
- data/ folder created with data/faq.json placeholder

### Dependencies
pyproject.toml lists all dependencies:
- openai>=1.40.0
- pydantic>=2.0.0
- pydantic-settings>=2.0.0
- langsmith>=0.1.0
- deepeval>=1.0.0
- rich>=13.0.0
- python-dotenv>=1.0.0

### Configuration
- Settings class in infrastructure/config/settings.py
- Inherits from BaseSettings
- Fields:
  openai_api_key: str
  openai_model: str = "gpt-4o"
  openai_temperature: float = 0.7
  openai_max_tokens: int = 1000
  langsmith_api_key: str | None = None
  langsmith_project: str = "teacher-assistant-phase-1"
  log_level: str = "INFO"
- model_config = SettingsConfigDict(
    env_file=".env", extra="ignore")

### Environment Template
- .env.example at project root with all variables:
  OPENAI_API_KEY=your-openai-api-key-here
  OPENAI_MODEL=gpt-4o
  OPENAI_TEMPERATURE=0.7
  OPENAI_MAX_TOKENS=1000
  LANGSMITH_API_KEY=your-langsmith-api-key-here
  LANGSMITH_PROJECT=teacher-assistant-phase-1
  LOG_LEVEL=INFO
- Each variable has inline comment explaining its purpose

### Exception Hierarchy
- domain/exceptions.py defines:
  LLMCallError(Exception) — OpenAI API failures
  ConfigurationError(Exception) — invalid config
  FAQLoadError(Exception) — faq.json load failures
  EvaluationError(Exception) — evaluation suite failures
- Each exception accepts message: str parameter
- Each exception calls super().__init__(message)
- Zero external imports in domain/exceptions.py

## Implementation Notes
- Use hatchling as build backend in pyproject.toml
- [tool.hatch.build.targets.wheel] packages =
  ["src/teacher_assistant"]
- pip install -e . must succeed with no errors
- data/faq.json initialized as empty list: []

## Constraints
- domain/exceptions.py must have zero imports
- No actual LLM calls in this cluster
- No UI or CLI in this cluster

## Out of Scope
- Docker configuration
- CI/CD setup
- Database configuration