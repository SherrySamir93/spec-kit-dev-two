"""LangSmith tracing configuration — sets environment variables at startup."""

import os

from teacher_assistant.infrastructure.config.settings import Settings


def configure_langsmith(settings: Settings) -> None:
    """Activate LangSmith tracing by setting the required environment variables.

    Returns immediately without error when the API key is absent or empty.
    """
    if not settings.langsmith_api_key:
        return
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project
